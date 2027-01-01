"""End-to-end API tests: the change loop from the demo script, over HTTP."""
import pytest
from fastapi.testclient import TestClient

from ff.api import create_app
from ff.db import StockRow

from .conftest import sunita_ops


@pytest.fixture
def client():
    return TestClient(create_app("sqlite://", inline_jobs=True))


def session(client):
    r = client.post("/v1/sessions", json={"language": "hi"})
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['token']}"}


def setup_sunita(client, auth):
    biz = client.post("/v1/businesses", json={"language": "hi"}, headers=auth).json()
    bid = biz["business_id"]
    assert "/money/savings" in biz["missing_fields"]
    p = client.post(f"/v1/businesses/{bid}/patches", json={"base_version": 0, "ops": sunita_ops()}, headers=auth)
    assert p.status_code == 201, p.text
    d = client.post(f"/v1/patches/{p.json()['patch_id']}/decision", json={"decision": "approve"}, headers=auth)
    assert d.status_code == 200, d.text
    return bid, d.json()


def test_cancel_respects_stock_limit_and_can_retry(client):
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    path = f"/v1/businesses/{bid}/operations"

    def submit(key, kind, **data):
        return client.post(path, headers=auth, json=dict(key=key, kind=kind, **data))

    item = dict(product="thali", qty=1)
    submit("add-unit", "add", **item).raise_for_status()
    submit("order-01", "order", customer="Asha", price=6000, **item).raise_for_status()
    with client.app.state.svc.sessions.begin() as db:
        db.get(StockRow, (bid, "thali")).available = 2_000_000_000

    def cancel():
        return submit("cancel-1", "cancel", order="order-01")

    assert cancel().status_code == 409
    assert client.get(path, headers=auth).json()["orders"][0]["status"] == "reserved"
    submit("waste-01", "waste", **item).raise_for_status()
    cancel().raise_for_status()
    cancel().raise_for_status()
    board = client.get(path, headers=auth).json()
    assert board["products"][0]["available"] == 2_000_000_000


def test_auth_required_and_scoped(client):
    assert client.post("/v1/businesses", json={}).status_code == 401
    assert client.post("/v1/businesses", json={}, headers={"Authorization": "Bearer nope"}).status_code == 401
    alice, bob = session(client), session(client)
    bid, _ = setup_sunita(client, alice)
    r = client.get(f"/v1/businesses/{bid}", headers=bob)
    assert r.status_code == 403 and r.headers["content-type"].startswith("application/problem+json")


def test_change_loop_end_to_end(client):
    auth = session(client)
    bid, decided = setup_sunita(client, auth)
    assert decided["new_version"] == 1
    assert decided["rebuild_plan"]["rebuild_up_to"] == 13  # nothing built yet

    started = client.post(f"/v1/businesses/{bid}/builds", json={}, headers=auth).json()
    first = client.get(f"/v1/builds/{started['build_id']}", headers=auth).json()
    assert first["status"] == "done" and first["stats"]["rebuilt"] == 13
    assert first["derived"]["breakeven"]["units_per_day"] == 2

    p = client.post(f"/v1/businesses/{bid}/patches", json={
        "base_version": 1, "ops": [{"op": "replace", "path": "/money/savings/value", "value": 2_500_000}]},
        headers=auth).json()
    d = client.post(f"/v1/patches/{p['patch_id']}/decision", json={"decision": "approve"}, headers=auth).json()
    plan = d["rebuild_plan"]
    assert [x["node"] for x in plan["dirty"]] == ["D3", "D6", "A4"] and plan["from_version"] == 1

    started = client.post(f"/v1/businesses/{bid}/builds", json={}, headers=auth).json()
    second = client.get(f"/v1/builds/{started['build_id']}", headers=auth).json()
    outcomes = {n["node"]: n["outcome"] for n in second["nodes"]}
    assert outcomes["D3"] == "cutoff" and outcomes["D6"] == "ran" and outcomes["A4"] == "ran"
    assert outcomes["A3"] == "cutoff" and outcomes["A5"] == "clean" and outcomes["D8"] == "clean"
    assert second["stats"]["rebuilt"] == 4 and second["stats"]["reused"] == 9
    assert second["stats"]["tokens_in"] + second["stats"]["tokens_out"] < second["stats"]["tokens_full_rerun_estimate"]

    got = client.get(f"/v1/businesses/{bid}", headers=auth).json()
    assert got["version"] == 2 and got["build"]["build_id"] == started["build_id"]
    assert got["missing_fields"] == []

    ev = client.get(f"/v1/businesses/{bid}/events", headers=auth).json()
    assert ev["chain_ok"] and len(ev["events"]) == 3


def test_invalid_patch_returns_issues(client):
    auth = session(client)
    bid = client.post("/v1/businesses", json={}, headers=auth).json()["business_id"]
    r = client.post(f"/v1/businesses/{bid}/patches", json={
        "base_version": 0, "ops": [{"op": "add", "path": "/money/savings", "value": {"value": 1.5, "source": "founder_said"}}]},
        headers=auth)
    assert r.status_code == 422 and r.json()["code"] == "patch.invalid" and r.json()["issues"]
    r = client.post(f"/v1/businesses/{bid}/patches", json={"base_version": 0, "ops": []}, headers=auth)
    assert r.status_code == 422 and r.json()["code"] == "request.invalid"


def test_warning_needs_confirmation_over_http(client):
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    p = client.post(f"/v1/businesses/{bid}/patches", json={
        "base_version": 1, "ops": [{"op": "replace", "path": "/plan/daily_units/thali/value", "value": 60}]},
        headers=auth).json()
    assert p["warnings"][0]["code"] == "plan.over_capacity"
    r = client.post(f"/v1/patches/{p['patch_id']}/decision", json={"decision": "approve"}, headers=auth)
    assert r.status_code == 409 and r.json()["code"] == "patch.needs_confirmation"
    r = client.post(f"/v1/patches/{p['patch_id']}/decision", json={"decision": "approve", "confirm_warnings": True},
                    headers=auth)
    assert r.status_code == 200


def test_idempotency_replays_and_guards_reuse(client):
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    h = {**auth, "Idempotency-Key": "k1"}
    a = client.post(f"/v1/businesses/{bid}/builds", json={"mode": "incremental"}, headers=h)
    b = client.post(f"/v1/businesses/{bid}/builds", json={"mode": "incremental"}, headers=h)
    assert a.json()["build_id"] == b.json()["build_id"]
    r = client.post(f"/v1/businesses/{bid}/patches", json={"base_version": 1, "ops": [
        {"op": "replace", "path": "/founder/alias", "value": "S"}]}, headers=h)
    assert r.status_code == 422 and r.json()["code"] == "idempotency.key_reused"


def test_revert_over_http(client):
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    p = client.post(f"/v1/businesses/{bid}/patches", json={
        "base_version": 1, "ops": [{"op": "replace", "path": "/money/savings/value", "value": 1}]}, headers=auth).json()
    client.post(f"/v1/patches/{p['patch_id']}/decision", json={"decision": "approve"}, headers=auth)
    r = client.post(f"/v1/patches/{p['patch_id']}/revert", headers=auth)
    assert r.status_code == 200 and r.json()["new_version"] == 3
    state = client.get(f"/v1/businesses/{bid}", headers=auth).json()["state"]
    assert state["money"]["savings"]["value"] == 4_000_000


def test_delete_me(client):
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    assert client.delete("/v1/founders/me", headers=auth).status_code == 204
    assert client.get(f"/v1/businesses/{bid}", headers=auth).status_code == 401


def test_plan_assistant_read_only_and_scoped(client, monkeypatch):
    from ff.runtime.models import V5OpenAIProvider
    from ff.agentsys.providers import ChatResult
    auth = session(client)
    bid, _ = setup_sunita(client, auth)
    route = f"/v1/businesses/{bid}/plan-intent"
    monkeypatch.setenv("FREELLMAPI_API_KEY", "dummy")
    calls = []

    def classify(self, **kwargs):
        calls.append(kwargs)
        return ChatResult(content="savings" if len(calls) == 1 else "approve")

    monkeypatch.setattr(V5OpenAIProvider, "complete", classify)
    data = {"phrase": "I can invest 25,000"}
    assert client.post(route, headers=session(client), json=data).status_code in (403, 404)
    assert not calls
    assert client.post(route, headers=auth, json=data).json() == {"field": "savings"}
    assert calls[0]["tools"] == []
    assert calls[0]["messages"][1]["content"] == "I can invest AMOUNT"
    assert client.post(route, headers=auth, json=data).json() == {"field": "unknown"}
    assert client.get(f"/v1/businesses/{bid}", headers=auth).json()["version"] == 1
