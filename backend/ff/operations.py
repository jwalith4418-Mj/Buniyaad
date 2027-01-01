"""Fulfilment and collections. All amounts are integer paise."""

import hashlib
import secrets
from datetime import timedelta
from typing import Annotated, Literal

from fastapi import Depends, Header
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from . import db
from .db import ShopAction as Action
from .ledger import today_local
from .store import Conflict, NotFound, StoreError


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    key: str = Field(pattern=r"^[a-zA-Z0-9_-]{8,64}$")


class Items(Command):
    product: str = Field(min_length=1, max_length=128)
    qty: int = Field(gt=0, le=100000)


class Stock(Items):
    kind: Literal["add", "waste"]


class Sale(Items):
    kind: Literal["order"]
    customer: str = Field(min_length=1, max_length=80)
    price: int = Field(gt=0, le=2000000000)


class Step(Command):
    kind: Literal["deliver", "cancel"]
    order: str


class Payment(Command):
    kind: Literal["payment", "refund"]
    order: str
    amount: int = Field(gt=0, le=2000000000)
    method: Literal["cash", "UPI"]


class Expense(Command):
    kind: Literal["expense"]
    note: str = Field(min_length=1, max_length=80)
    amount: int = Field(gt=0, le=2000000000)


def change_stock(stock, delta):
    available = stock.available + delta
    if not 0 <= available <= 2_000_000_000:
        raise Conflict("Check available stock before continuing.")
    stock.available = available


def catalog(s, bid):
    biz = s.get(db.BusinessRow, bid, with_for_update=True)
    if not biz:
        raise NotFound("Business unavailable")
    state = s.get(db.SnapshotRow, (bid, biz.head_version)).state
    result = {}
    for p in state.get("products", []):
        name = p.get("name") or {}
        inputs = [
            (i.get("amount") or {}).get("value")
            for i in p.get("inputs", [])
            if i.get("per") == "unit"
        ]
        cost = sum(inputs) if inputs and None not in inputs else None
        stock = s.get(db.StockRow, (bid, p["id"]))
        result[p["id"]] = dict(
            product=p["id"],
            label=name.get("en") or name.get("hi") or p["id"],
            price=(p.get("price") or {}).get("value"),
            cost=cost,
            available=stock.available if stock else 0,
            target=(
                state.get("plan", {}).get("daily_units", {}).get(p["id"]) or {}
            ).get("value"),
        )
    return result


def execute(s, bid, cmd, products):
    data = cmd.model_dump()
    previous = s.get(Action, (bid, cmd.key))
    if previous:
        if previous.data != data:
            raise Conflict("This reference was already used for a different action.")
        return
    day = today_local().isoformat()
    row = Action(business_id=bid, key=cmd.key, data=data, date=day)
    if isinstance(cmd, Items):
        p = products.get(cmd.product)
        if not p:
            raise Conflict("Product no longer available.")
        stock = s.get(db.StockRow, (bid, cmd.product))
        if not stock:
            stock = db.StockRow(business_id=bid, product=cmd.product, available=0)
            s.add(stock)
        change_stock(stock, cmd.qty if cmd.kind == "add" else -cmd.qty)
        row.label = p["label"]
        if isinstance(cmd, Sale):
            if cmd.price != p["price"]:
                raise Conflict("The price changed. Refresh to review the new price.")
            row.amount = cmd.qty * cmd.price
            row.cost = cmd.qty * p["cost"] if p["cost"] is not None else None
            if max(row.amount, row.cost or 0) > 2000000000:
                raise StoreError("Split this into smaller orders.")
            row.status = "reserved"
    elif isinstance(cmd, Expense):
        row.amount = cmd.amount
        row.label = cmd.note
        s.add(
            db.LedgerEntryRow(
                id="ord_" + secrets.token_hex(12),
                business_id=bid,
                date=day,
                units={},
                expenses_paise=cmd.amount,
                via="orders",
                confidence={"all": 1.0},
                status="confirmed",
                confirmed_at=db.utcnow(),
            )
        )
    else:
        order = s.get(Action, (bid, cmd.order))
        if not order or order.status not in ("reserved", "delivered"):
            raise Conflict("Order is closed or missing.")
        row.label = order.data["customer"]
        if isinstance(cmd, Payment):
            row.amount = cmd.amount if cmd.kind == "payment" else -cmd.amount
            if not 0 <= order.paid + row.amount <= order.amount:
                raise Conflict("Check the remaining balance.")
            order.paid += row.amount
        elif order.status != "reserved":
            raise Conflict("Already delivered.")
        elif cmd.kind == "cancel":
            if order.paid:
                raise Conflict(
                    "Return the advance and record the refund before cancelling."
                )
            stock = s.get(db.StockRow, (bid, order.data["product"]))
            change_stock(stock, order.data["qty"])
            order.status = "cancelled"
        else:
            order.status = "delivered"
            row.amount, row.cost = order.amount, order.cost
            s.add(
                db.LedgerEntryRow(
                    id="ord_" + secrets.token_hex(12),
                    business_id=bid,
                    date=day,
                    units={order.data["product"]: order.data["qty"]},
                    sales_paise=row.amount,
                    via="orders",
                    confidence={"all": 1.0},
                    status="confirmed",
                    confirmed_at=db.utcnow(),
                )
            )
    s.add(row)


def board(s, bid, products):
    day = today_local().isoformat()
    query = (
        select(Action)
        .where(Action.business_id == bid)
        .order_by(Action.created_at.desc())
    )
    since = (today_local() - timedelta(days=6)).isoformat()
    week = {}
    for r in s.scalars(query.where(Action.date >= since)):
        summary = week.setdefault(
            r.date, dict(day=r.date, sales=0, received=0, spent=0)
        )
        field = {
            "deliver": "sales",
            "payment": "received",
            "refund": "received",
            "expense": "spent",
        }.get(r.data["kind"])
        if field:
            summary[field] += r.amount
    recent = list(s.scalars(query.where(Action.date == day)))
    orders = list(
        s.scalars(
            query.where(
                Action.status.in_(["reserved", "delivered"]),
                (Action.status == "reserved") | (Action.paid < Action.amount),
            )
        )
    )
    delivered = [r for r in recent if r.data["kind"] == "deliver"]
    sales = sum(r.amount for r in delivered)
    margin = (
        None
        if any(r.cost is None for r in delivered)
        else sales - sum(r.cost for r in delivered)
    )
    receipts = {
        m: sum(r.amount for r in recent if r.data.get("method") == m)
        for m in ("cash", "UPI")
    }
    spent = sum(r.amount for r in recent if r.data["kind"] == "expense")
    sold = {}
    for entry in s.scalars(
        select(db.LedgerEntryRow).where(
            db.LedgerEntryRow.business_id == bid,
            db.LedgerEntryRow.date == day,
            db.LedgerEntryRow.via == "orders",
            db.LedgerEntryRow.status == "confirmed",
        )
    ):
        for product, count in entry.units.items():
            sold[product] = sold.get(product, 0) + count
    for p in products.values():
        p["reserved"] = sum(
            o.data["qty"]
            for o in orders
            if o.status == "reserved" and o.data["product"] == p["product"]
        )
        # Use the frozen order quantities even if prices have since changed.
        p["sold"] = sold.get(p["product"], 0)
        p["short"] = max(
            0, (p["target"] or 0) - p["sold"] - p["reserved"] - p["available"]
        )
    return dict(
        day=day,
        week=list(week.values()),
        products=list(products.values()),
        sales=sales,
        margin=margin,
        receipts=receipts,
        spent=spent,
        due=sum(r.amount - r.paid for r in orders if r.status == "delivered"),
        orders=[
            dict(
                **r.data,
                label=r.label,
                day=r.date,
                status=r.status,
                paid=r.paid,
                total=r.amount,
            )
            for r in orders
        ],
        activity=[
            dict(r.data, day=r.date, label=r.label, amount=r.amount)
            for r in s.scalars(query.limit(50))
        ],
    )


def install(app, svc, founder, owned, guard):
    path = "/v1/businesses/{business_id}/operations"

    @app.get(path)
    def summary(business_id: str, founder_id: str = Depends(founder)):
        with guard():
            owned(business_id, founder_id)
            with svc.sessions.begin() as s:
                return board(s, business_id, catalog(s, business_id))

    @app.post(path)
    def apply(
        business_id: str,
        body: Annotated[
            Stock | Sale | Step | Payment | Expense, Field(discriminator="kind")
        ],
        founder_id: str = Depends(founder),
    ):
        with guard():
            owned(business_id, founder_id)
            with svc.sessions.begin() as s:
                execute(s, business_id, body, catalog(s, business_id))
        return {"ok": True}

    @app.post(path + "/invite")
    def invite(business_id: str, founder_id: str = Depends(founder)):
        with guard():
            owned(business_id, founder_id)
            token = secrets.token_urlsafe(32)
            with svc.sessions.begin() as s:
                s.add(
                    db.OrderInvite(
                        digest=hashlib.sha256(token.encode()).hexdigest(),
                        business_id=business_id,
                        expires=db.utcnow() + timedelta(hours=1),
                    )
                )
        return {"token": token}

    @app.post("/v1/shop")
    def checkout(x_invite: Annotated[str, Header()], body: Sale | None = None):
        with guard(), svc.sessions.begin() as s:
            invite = s.get(
                db.OrderInvite,
                hashlib.sha256(x_invite.encode()).hexdigest(),
                with_for_update=True,
            )
            if not invite or invite.expires <= db.utcnow():
                raise NotFound("This order link is invalid or expired.")
            bid = invite.business_id
            products = catalog(s, bid)
            if invite.used and (not body or invite.used != body.key):
                raise Conflict("This link has already been used.")
            if not body:
                return [
                    {k: p[k] for k in ("product", "label", "price")}
                    for p in products.values()
                    if p["available"] and p["price"]
                ]
            if not invite.used and s.get(Action, (bid, body.key)):
                raise Conflict("Choose a new order reference.")
            execute(s, bid, body, products)
            invite.used = body.key
            return {"ok": True}
