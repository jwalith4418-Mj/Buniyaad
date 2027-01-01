# Inside Buniyaad

[Setup](../START-HERE.md) · [Shift report](Field-notes.md) · [Overview](../README.md)

[Mermaid sources](diagrams/) · [SaaS pilot slides](Buniyaad.pptx)

## Checkout and retry flow

The buyer uses a one-hour invitation. The founder manages delivery and cancellation through the authenticated operations endpoint.

~~~mermaid
flowchart TD
    A[Buyer submits order to POST /v1/shop] --> B{Valid invitation?}
    B -->|No| C[404 Invalid or expired]
    B -->|Yes| D{Invitation already used?}
    D -->|Yes| E{Same key and payload?}
    E -->|Yes| F[200 Existing order]
    E -->|No| G[409 Conflict]
    D -->|No| H{New key, current price and enough stock?}
    H -->|No| G
    H -->|Yes| I[Reserve units and consume invitation in one transaction]
    I --> J[200 Order accepted]
    J --> K{Founder action}
    K -->|Deliver| L[Record sale in ledger]
    K -->|Cancel| M{Advance cleared and room for returned stock?}
    M -->|Yes| N[Restore units and close order]
    M -->|No| O[409 Keep reservation open]
~~~

The operations handler checks the same stock range for additions, reservations and cancellations. A failed cancellation rolls back the transaction. The founder can retry with the same key once there is room. A successful retry restores the units only once.

Run `python benchmark_checkout.py` from `backend` to reproduce the two-buyer SQLite test. Run `python -m pytest tests/test_api.py` to check cancellation and retry behavior.

[Operations handler](../backend/ff/operations.py) · [Benchmark](../backend/benchmark_checkout.py)

## From a sentence to an operating workspace

~~~mermaid
sequenceDiagram
    autonumber
    actor F as Founder
    participant U as Intake
    participant R as Researcher
    participant P as Planner
    participant S as Business store
    participant C as Compiler
    F->>U: Choose idea or current business
    opt Live drafting requested
        U->>R: Description, mode and language
        R-->>P: Buyer hypothesis and question
        P-->>U: Offer, test and draft copy
    end
    F->>U: Review wording and enter actual numbers
    U->>S: Validate and preview
    S-->>F: Cost estimate, cash left and warnings
    F->>S: Confirm
    S->>S: Commit version, launch notes and opening stock
    S->>C: Build first kit
    C-->>F: Plan, price board, catalogue and summaries
~~~

The setup page calls a role-specific model pipeline. Each role receives messages and no tools. The founder can edit the combined text before saving it. The model cannot set opening cash, book revenue or commit changes. First launch supports one product or service. The longer interview is a separate entry point.

[Launch handler](../backend/ff/launch.py) · [Atomic write](../backend/ff/store.py) · [Intake UI](../frontend/src/features/intake/Launch.tsx)

## What the office remembers

| Store | Scope | What reaches the next task |
|---|---|---|
| Snapshots | Business and version | Founder-confirmed inputs and plan |
| Launch brief | One confirmed setup | Private notes visible on reopening that business |
| Company streams | Owner, business and department | Latest goal plus up to four notes or results from each of the department and shared streams. Each body is clipped to 330 characters. |
| Agent memory | Business and key | Key/value context for the agent system |
| Derivation cache | Inputs and prior work | Reusable computation results |
| Operations | Business and request key | Stock, reservations, payments and fulfilled sales |

The launch brief stays in the workspace. The replay writes a shared founder note, a private Finance note and the planner’s proposal into the real office memory streams. It reads Marketing’s view for the writer. The interactive launch coach has two roles. The scripted four-role replay adds a writer and analyst.

Front office coordinates tasks. Marketing prepares outreach. Finance handles costing questions. Operations covers fulfilment. Engineering supports implementation. A department name alone does not establish that a worker ran.

[Office memory](../backend/ff/runtime/factory.py) · [Department definitions](../backend/ff/runtime/agents/loader.py) · [Agent storage](../backend/ff/agentsys/store.py)

## Database map

~~~mermaid
erDiagram
    FOUNDERS ||--o{ SESSIONS : authenticates
    FOUNDERS ||--o{ BUSINESSES : owns
    BUSINESSES ||--o| FOUNDER_LAUNCHES : starts
    BUSINESSES ||--|{ SNAPSHOTS : versions
    BUSINESSES ||--|{ EVENTS : records
    BUSINESSES ||--o{ PATCHES : reviews
    BUSINESSES ||--o{ BUILDS : compiles
    BUSINESSES ||--o{ SHOP_STOCK : holds
    BUSINESSES ||--o{ SHOP_INVITES : issues
    BUSINESSES ||--o{ SHOP_ACTIONS : transacts
    BUSINESSES ||--o{ LEDGER_ENTRIES : books
    BUSINESSES ||--o{ AGENT_MEMORY : recalls
    BUSINESSES ||..o{ FACTORY_ENTRIES : scopes
    BUSINESSES {
       string id PK
       string founder_id FK
       int head_version
       int event_seq
       string last_event_hash
    }
    SHOP_ACTIONS {
       string business_id PK
       string key PK
       json data
       int amount
       int paid
       string status
       string date
    }
    SHOP_STOCK {
       string business_id PK
       string product PK
       int available
    }
    SNAPSHOTS {
       string business_id PK
       int version PK
       json state
       string state_hash
    }
~~~

The dashed factory link represents application-level scope. SQLite stores relational keys, integer paise and structured JSON. The financial ledger is separate from the token meter. SQLite file connections use WAL and BEGIN IMMEDIATE. The stock check, reservation and order write share one transaction. Retrying the same business key and payload returns without repeating the effect. Reusing a key for a different payload produces a conflict. Similar orders with different keys are distinct.

[Table definitions](../backend/ff/db.py) · [Order rules](../backend/ff/operations.py) · [Sales checks](../backend/ff/ledger.py)

## Order lifecycle

~~~mermaid
stateDiagram-v2
    [*] --> Reserved: Price and stock checked
    Reserved --> Reserved: Record deposit or refund
    Reserved --> Cancelled: Paid balance zero, release units
    Reserved --> Delivered: Confirm handover and book sale
    Delivered --> Delivered: Record partial collection
    Delivered --> Settled: Paid equals total
    Cancelled --> [*]
    Settled --> [*]
~~~

Settled is a derived display state. An order paid before handover closes on delivery. Payment and refund records describe money the seller already transferred or received. Each handover creates a confirmed Hisaab entry once. A later collection changes receipts without posting another sale. Manual Hisaab entries do not alter shop stock.

## When an assumption changes

~~~mermaid
flowchart LR
  A[Approved version] --> B[Check changed paths]
  B --> C{Input affected?}
  C -->|No| R[Reuse previous output]
  C -->|Yes| D[Recompute node]
  D --> E{Output changed?}
  E -->|No| F[Stop this branch]
  E -->|Yes| G[Check dependent nodes]
  G --> C
~~~

Initial setup builds inline after the database commit. Subsequent rebuilds can use the jobs worker, which emits progress and checks for newer versions. In the Sunita fixture, dropping savings from ₹40,000 to ₹25,000 changes cash after setup from ₹22,000 to ₹7,000. Of 13 steps, nine reuse previous results and four run again. Two outputs change. Price stays at ₹60.

Default checks need five observed days. Unit checks look back seven days and revenue checks look back fourteen. The two-day demo cannot establish an enduring trend. Use What-if to explore a lower batch size and review a larger sample before changing the plan.

## API guide

Founder paths require the founder session. The pickup page uses an expiring invitation. See the running server’s /docs for request schemas.

| Method and path | Purpose |
|---|---|
| POST /v1/sessions | Consent and session |
| POST /v1/businesses | Allocate an empty workspace |
| GET /v1/launch | List the signed-in founder’s businesses |
| POST /v1/launch/coach | Request two live drafts |
| POST /v1/businesses/{id}/launch | Preview, then confirm setup |
| GET or POST /v1/businesses/{id}/operations | Read totals or apply a stock, order, payment or expense event |
| POST /v1/businesses/{id}/operations/invite | Issue one pickup invitation |
| POST /v1/shop | Read a public menu or submit an order using X-Invite |
| GET /v1/businesses/{id}/ledger | Read confirmed entries |
| GET /v1/factory/board | Department activity for one business |
| POST /v1/factory/order | Submit an office work order, separate from customer checkout |

## Before a hosted pilot

Keep the prototype on loopback. Review access controls, account recovery, retention and deletion across memory stores, invitation abuse, rate limits, backups, authorized payment reconciliation and corrections after fulfilment. Test concurrent workloads and migrations before considering a server database. The replay provides no throughput or scale guarantee.
