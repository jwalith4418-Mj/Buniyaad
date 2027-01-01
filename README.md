<div align="center">

# Buniyaad · बुनियाद

**A Hindi and English workspace for founders running a business on their own.**

GHCI 27　·　Founder’s Edge　·　Local prototype

[Introduction](#introduction)　·　[Problem](#problem-statement)　·　[Solution](#solution)　·　[Office tour](#inside-the-office)　·　[Safety](#agent-safety)　·　[Benchmarks](#benchmarks)　·　[Tech stack](#tech-stack)　·　[Setup](#run-locally)

</div>

![The actual Buniyaad office in first-person view. Department signs line the central corridor and the top bar shows work waiting for the founder.](docs/office.png)

*The view from reception. Walk to a desk to inspect a task, or open **Menu → My businesses** to go straight to the shop.*

[SaaS pilot slides](docs/Buniyaad.pptx) · [Architecture guide](docs/Architecture.md) · [Mermaid sources](docs/diagrams/)

## Introduction

**Sunita sold 14 lunches on Wednesday and 14 on Thursday. Why did she collect ₹300 more on Thursday?**

If she takes the extra money as a sign that demand is growing, she might buy more vegetables tomorrow. Her order book tells a different story. A student came back on Thursday to settle Wednesday’s bill.

That distinction is the reason we built Buniyaad. It helps a founder turn a skill into a first offer, keep track of what actually happened, and decide what to try next.

Sunita runs a fictional tiffin service in Gwalior. Her two mornings come from a [reproducible simulation](docs/Field-notes.md). The software processed the orders, recorded the payments and generated the agent drafts. No real customers were involved.

## Problem statement

A home cook can know the cost of every ingredient and still struggle to answer three questions.

- **Before opening**, can I cover my setup costs and still afford ingredients?
- **During lunch**, which orders are spoken for, which have been handed over, and who still owes money?
- **Before buying ingredients again**, did more people want lunch, or did someone finally pay an old bill?

The person answering those questions may also be cooking, taking calls and packing every order. Asking her to keep a business plan, a sales sheet and a chat assistant up to date means asking her to enter the same facts several times.

The Founder’s Edge challenge is to make that work manageable for someone who cannot hire a planner, a bookkeeper and a marketing team.

## Solution

Buniyaad gives each business its own plan, order book and history. The founder can speak or type in Hindi or English. Generative AI helps with the open questions, such as whom to approach and how to describe an offer. The application calculates prices, stock and balances from the numbers the founder confirms.

### What you get

| Starting point | What you bring | What you leave with |
|---|---|---|
| **I have an idea** | A skill, a possible customer and the time and money you can spare | A proposed first offer, a demand test, a costed plan and a draft announcement |
| **I already sell** | One current product or service, its costs, available units and daily capacity | An opening stock count, pickup orders, a packing list, payment records and daily totals |
| **I want to grow** | Recorded sales and a change you’re considering | A comparison with your target and a way to try a different price, volume or budget before adopting it |

Each workspace starts with one offer. You can switch between businesses without mixing their stock. Existing sellers enter opening figures manually. Historical invoices and bank transactions are outside the current intake.

## Inside the office

### 1 · Before opening, find the first buyer

Sunita starts with a question she could ask in her own kitchen.

> मैं सुबह चार घंटे काम कर सकती हूँ। क्या ग्वालियर के छात्र ₹60 में घर का बना खाना लेने आएँगे?
>
> I can work four hours in the morning. Would students in Gwalior pick up a home-cooked lunch for ₹60?

With live coaching enabled, the researcher suggests a student who wants an alternative to hostel food. The planner gets that suggestion and proposes a small campus pickup trial. Sunita can edit the proposal before saving it.

She enters **₹60 per plate**, **₹23 in direct costs** and **six minutes of preparation per plate**. Thirty plates take three of her four available hours. Each sale leaves ₹37 before overhead. She has enough time to make thirty. She still needs a reason to believe thirty people will buy.

The launch kit includes a price board, catalogue, first-month plan, business report and spoken summary. The [business compiler](#how-a-change-reaches-the-business-plan) keeps the calculations behind those materials connected.

### 2 · At the writer’s desk, check the promise

![The Content Writer working on a launch post for Sunita Tiffins. The desk monitor and task board show the current assignment.](docs/writer.png)

*An earlier live office rehearsal. The task board names the assignment and the monitor shows its status. Press **E** at the desk to inspect the work.*

In the recorded two-shift simulation, the planner suggested taking orders in the morning for noon pickup. Sunita had never promised a noon pickup. The final writer draft kept the agreed price and city and left out the time.

> Sunita Tiffins lunch ₹60 Gwalior pickup only.

That is the actual draft. It went into the simulated Marketing feed. Sunita would still need to add a collection point and review the wording before sending it to anyone.

<details>
<summary><strong>Office map and keyboard controls</strong></summary>

![Overhead view of the office showing the central aisle and the desks in each department.](docs/office-map.png)

| To do this | Use |
|---|---|
| Move through the office | Click the scene, then use WASD or the arrow keys |
| See the whole floor | O |
| Find the writer | Type <code>/go Content Writer</code> in the command box |
| Inspect a nearby agent’s computer | E |
| Speak to the nearby agent | Hold T, then release |
| See the controls or leave a panel | K for help, Esc to leave |
| Skip the 3D floor | Open **My businesses** or visit <code>/launch</code> after signing in |

The office groups work into Front office, Marketing, Finance, Operations and Engineering. A desk shows a role. The activity indicator tells you whether that role has a running task.

</details>

### 3 · At 9:20, three lunches leave the kitchen

The first customer reserves three plates. Available stock falls from 30 to 27. The customer pays ₹30 by UPI and collects the food. Sunita records the payment and confirms handover.

![Orders and cash screen with ₹180 in delivered sales, ₹30 received, ₹150 still due and 27 plates available. A payment reminder is open for review.](docs/first-order.png)

*A recreation of the first order in the running app. Read the top row from left to right, then find the outstanding ₹150 beside Buyer 1.*

The sale is worth ₹180. Only ₹30 has come in. The remaining ₹150 stays attached to the order. The app prepares a reminder from those figures. It waits for Sunita to decide whether to use it.

When the customer pays the next morning, Sunita records one collection. The kitchen does not receive a second order, stock stays unchanged, and the sales ledger still contains one sale.

### 4 · At closing time, decide what to cook tomorrow

| Simulated morning | Plates sold | Sales | Money received | Still owed |
|---|---:|---:|---:|---:|
| Wed, Dec 30 | 14 | ₹840 | ₹690 | ₹150 |
| Thu, Dec 31 | 14 | ₹840 | ₹990 | ₹0 |

**The ₹300 difference comes from one ₹150 balance.** Wednesday’s receipts fell ₹150 below sales. Thursday’s receipts rose ₹150 above sales when the balance came in. The number of plates sold never changed.

Sunita planned for 30 plates and sold 14 each day. The analyst suggested asking one student group for preorders. That gives her a concrete question to answer before spending more on ingredients. The app’s longer-term sales checks wait for at least five observed days.

[![Interactive replay paused at the second close, showing 16 available plates, ₹840 in sales and ₹990 collected.](docs/replay-preview.png)](frontend/public/shift-replay.html)

*Replay the two mornings. Choose **Dec 30 close**, press **Next event** twice and watch yesterday’s payment arrive. Select a role beneath the timeline to read its saved response.*

**Try it without a model key.** After cloning, open [shift-replay.html](frontend/public/shift-replay.html) in a browser. GitHub shows the source of the file. In the running app, choose **My businesses → Watch a sample business**. The saved replay contains 54 events and works offline.

## Agent safety

### Should a copywriter see the cash balance?

A simple way to build a team of AI agents is to put the full conversation, financial records and available tools into every agent’s prompt. That makes passing work around easy. It also gives a copywriter access to information that has no place in a lunch announcement.

Buniyaad separates the information a role receives from the actions it can take. The comparison below uses a hypothetical team with shared context and unrestricted tools. Other agent systems can implement similar safeguards. We have not run a head-to-head security evaluation.

| Failure to prevent | How Buniyaad handles it | What we checked |
|---|---|---|
| A private cash figure reaches Marketing | The office memory reader selects the shared stream and the assigned department. | A Finance-only ₹40,000 note was present for Finance and absent from the writer’s context. [Replay code](scripts/replay_business.py) |
| A persuasive draft changes the books | The launch researcher and planner receive no tools. The founder reviews the inputs before the server commits a plan. | Preview left the plan at version zero. A repeated confirmation did not add opening stock twice. [Launch test](backend/tests/test_launch.py) |
| A customer edits the price or buys the last item twice | The server checks the quoted price and reserves stock in a database transaction. | A changed price was rejected. Two customers competing for the last unit could not both reserve it. [Order test](backend/tests/test_shop.py) |
| A retry duplicates a sale | Each shop action has a request key. Reusing it with a different payload produces a conflict. | We repeated the winning order and handover in 25 rounds. The ledger contained 25 sales. [Race results](docs/checkout-race.json) |
| A burst of model requests exceeds the local allowance | The usage meter reserves capacity before sending requests and reconciles usage afterwards. | Sixteen concurrent attempts each requested a quarter of the test limit. Four reservations succeeded. [Budget tests](backend/tests/test_global_budget.py) |

**Where human judgment still matters.** Sunita can accidentally put private information in a shared note. A model can propose an unsupported pickup time. A recorded UPI payment can be wrong if she enters it incorrectly. The model gateway may forward an opted-in prompt to an external provider. Use fictional data in the demo and keep the server on loopback.

## How a change reaches the business plan

Suppose Sunita has to return ₹15,000 of her ₹40,000 in savings to the household budget. She still needs ₹18,000 for equipment. Her cash after setup falls from **₹22,000 to ₹7,000**. The price of a lunch is still ₹60.

The compiler records which inputs each calculation or document reads. When Sunita approves the new budget, it checks those dependencies. A step whose inputs match can reuse its earlier result. If a recalculation produces the same output, the change can stop there.

~~~mermaid
flowchart TD
    A[Founder approves a change] --> B[Save a new business version]
    B --> C{Did this step use a changed input?}
    C -->|No| D[Reuse the earlier result]
    C -->|Yes| E[Run the step]
    E --> F{Did its output change?}
    F -->|No| G[Stop this branch]
    F -->|Yes| H[Check dependent steps]
    H --> C
~~~

In the seeded Sunita example, four steps ran, two produced different results and nine reused earlier work. The price board stayed intact. The [architecture guide](docs/Architecture.md) shows the database relationships, department memory, order lifecycle and API routes.

## Benchmarks

### Does selective rebuilding give the same answer?

We tested a home lunch service, a tailoring business and a snack stall. Each had five combinations of prices and savings. For each of those 15 profiles, we changed one input at a time and compared the result with a full build of that same edited version.

**45 of 45 output comparisons matched.** The incremental builds executed 327 of the 585 steps taken by full builds, a **44.1% reduction in steps**.

| Change | Cases | Median steps run | Incremental median | Full median |
|---|---:|---:|---:|---:|
| Reduce savings by ₹15,000, stopping at zero | 15 | 4 of 13 | 23.7 ms | 30.0 ms |
| Raise the first item’s price by ₹5 | 15 | 10 of 13 | 31.3 ms | 30.3 ms |
| Halve the first item’s daily target | 15 | 7 of 13 | 27.3 ms | 30.7 ms |
| **All edits** | **45** | **7 of 13** | **27.3 ms** | **30.3 ms** |

The price edit was about one millisecond slower with selective rebuilding. It affects most of the plan, leaving less work to skip. These timings cover local builds with scripted text and speech. They do not measure live inference speed or token savings.

<details>
<summary><strong>Method, raw observations and reproduction commands</strong></summary>

Windows, Python 3.13.17, in-memory SQLite, FakeLLM and FakeSpeech. Each pair starts with a fresh business and an initial full build. We approve one change, time an incremental build, then force a full build of the same version. The order is fixed to prevent the full build from filling the cache for the edit. The benchmark compares the complete derived objects. It counts both recomputed and early-stop steps as executed.

Each pair ran once. The median combines variations in inputs, not repeated timing samples for a single plan. Treat millisecond differences as descriptive. The currency checker found zero amounts outside its allowed set in 555 extracted mentions. A number appearing in the allowed set does not prove that the sentence used it correctly.

After [development setup](START-HERE.md), run from the repository root.

~~~powershell
backend\.venv\Scripts\python.exe scripts/benchmark_rebuilds.py
backend\.venv\Scripts\python.exe backend/benchmark_checkout.py
backend\.venv\Scripts\python.exe scripts/replay_business.py --seed 27
~~~

[Build benchmark](scripts/benchmark_rebuilds.py) · [45 raw pairs](docs/rebuilds.json) · [Checkout benchmark](backend/benchmark_checkout.py) · [Checkout results](docs/checkout-race.json)

</details>

### Can two customers reserve the last plate?

We offered one unit to two customers at the same time, using separate invitations. We repeated this 25 times against a file-backed SQLite database. Each round also repeated the winning request and the delivery confirmation.

| Check | Observed |
|---|---:|
| Initial requests | 50 |
| Accepted reservations | 25 |
| Out-of-stock conflicts | 25 |
| Repeated order and delivery requests | 50 |
| Confirmed sales in the ledger | 25 |
| Duplicate sales | 0 |

This checks consistency under a specific two-buyer race. It does not establish how many customers a hosted service could support.

### What did the live model actually do?

The [recorded run](docs/replay.json) used one model through FreeLLMAPI and Kilo, **NVIDIA Nemotron 3.5 Lightning**. The interactive coach uses the first two roles. The simulation adds the writer and analyst and passes the outputs between them.

| Role | Work returned | Reported tokens |
|---|---|---:|
| Market researcher | A likely buyer and a question about hostel meals | 1,269 |
| Launch planner | A pickup offer and a campus trial | 2,847 |
| Content writer | A draft with Gwalior and the ₹60 price | 1,549 |
| Operations analyst | The 16-plate gap and a preorder experiment | 2,136 |
| **Four returned outputs** | **786 input and 7,015 output tokens** | **7,801** |

Five simulated hours ran in **153.8 seconds** on December 31, 2026. That time includes the model calls and the local scenario. Earlier attempts included a gateway failure and a truncated draft. [Field notes and limitations](docs/Field-notes.md) document those attempts separately.

## Tech stack

| Part | Technology | Responsibility |
|---|---|---|
| Founder screens | React 19, TypeScript, Tailwind, TanStack Query, Zustand | [Intake](frontend/src/features/intake/Launch.tsx), business switching and [daily operations](frontend/src/features/studio/Orders.tsx) |
| 3D office | Three.js, React Three Fiber, Electron | [Office floor](frontend/src/features/office), desks, task status and [desktop shell](desktop/main.cjs) |
| Speech and AI | Local faster-whisper, OpenAI-compatible gateway, FreeLLMAPI | Voice transcription and [role-specific drafts](backend/ff/launch.py) |
| Business rules | Python, FastAPI, Pydantic | [Financial calculations](backend/ff/nodes/finance.py), [stock and payments](backend/ff/operations.py), request validation |
| Storage | SQLAlchemy, SQLite | [Versioned plans](backend/ff/store.py), orders, ledger entries and [office memory](backend/ff/runtime/factory.py) |
| Verification | pytest, Vitest, Playwright | [Automated checks](VERIFICATION.md), [browser rehearsal](scripts/rehearse_forge.py) and [seeded replay](scripts/replay_business.py) |

## Run locally

**To explore the story**, clone the repository and open <code>frontend/public/shift-replay.html</code>. You do not need a server or an API key.

**To run the application on Windows**, install Python 3.13, Node.js 24 and npm. Open PowerShell in the repository root.

~~~powershell
py -3.13 -m venv backend\.venv
.\Start-Buniyaad.cmd
~~~

Choose Hindi or English, review consent, then open **My businesses**. Choose **I have an idea** or **I already sell**. The guided interview asks one question at a time. Some operations and technical screens are English-only.

Manual setup, calculations and orders work locally. Live coaching requires a configured gateway. The default compiler uses scripted copy. The [setup guide](START-HERE.md) covers browser mode, model configuration, speech, testing and troubleshooting.

## What remains to be tested

Buniyaad creates a local workspace. It does not register a legal business, import a seller’s history, verify bank deposits or publish social posts. A pickup link on loopback works on the host computer. The simulation demonstrates software behavior and cannot tell us whether students in Gwalior want this lunch.

The next useful test is a week with willing sellers. Can a first-time founder make an offer without help? How long does evening reconciliation take? How many unpaid orders get missed? Does asking for preorders reduce unsold portions?

Those answers would tell us whether Sunita can spend less time reconstructing yesterday and make a better decision about tomorrow’s lunch.

---

[Founder’s Edge submission](docs/Founder-Edge-Pitch.md) · [Four-minute walkthrough](docs/Demo.md) · [Test record](VERIFICATION.md) · [Office asset credits](frontend/public/office-assets/CREDITS.md)
