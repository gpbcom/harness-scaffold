# 🎫 T5.14: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One check shared by every session, no agent stopped, a dead holder's lock released ([REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).
- Tests pass on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- Pydantic models in `model/`, no `@classmethod` ([D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)), kebab-case data ([D38](../../specs/06-decisions/technical/d38-kebab-case-data-names.md)).
- No new dependency: [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock) do not change ([PLAN.md](PLAN.md)).
- No invented facts: sizes, folder and back-off are Proposed in REQ-T06-09 (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How sessions share state | Lock files with OS locks | A shared server process, or a lock-free file with a timestamp | No liveness through a service; each try reads files |
| [📜 D2](#d2) | How a dead holder is found | A per-share `.lock` that is held while alive | A pid or heartbeat in the share file | A corrupt share file can block (follow-up) |
| [📜 D3](#d3) | Size of a share | Given by the caller, held for the agent's life | A fixed share, or measured use | The caller must know its sizes |
| [📜 D4](#d4) | Back-off after a 429 | Provider's delay, else 30 s doubling to 10 min, never earlier | A fixed delay | Details are a conservative reading |
| [📜 D5](#d5) | Share above the whole budget | Refused at once | Wait for ever | A caller error surfaces as an exception |
| [📜 D6](#d6) | Where the report's waiting state comes from | State supplied, wiring left to the run | Wire the report here | AC6 is shown by the state only |
| [📜 D7](#d7) | Where the models live | `model/credit/` apart from `orchestrator/credit/` | One folder | Two folders for one feature |
| [📜 D8](#d8) | Folder layout move in this ticket | Moved here, as the person asked | A separate ticket | A large commit with unrelated files |

## <a id="d1"></a>📜 D1: How sessions share state

**Chosen:** one folder per provider with `ledger.lock`, `hold.json` and `shares/` · **Where:** [`ledger.py:21`](../../../src/hscaffold/orchestrator/credit/ledger/ledger.py#L21), [`lock.py:72`](../../../src/hscaffold/orchestrator/credit/lock/lock.py#L72) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Files and OS locks (`flock`, `msvcrt.locking`) | Standard library only, so no dependency. The system releases the lock when the process dies (AC5). | The Windows path has not run yet (review note). `acquire` polls. |
| A shared server process | Would decide in one place. | Not named by D41 or REQ-T06-09 as an option; it would need a lifecycle. Open point: no worker recorded weighing it. |

**Trade-off:** each try locks and reads files, in exchange for no service and no dependency.

**Revisit when:** the full-matrix run shows a Windows fault, or tries become frequent enough for the polling to matter.

## <a id="d2"></a>📜 D2: How a dead holder is found

**Chosen:** a share counts as live while its `.lock` is held · **Where:** [`ledger.py:146`](../../../src/hscaffold/orchestrator/credit/ledger/ledger.py#L146) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Probe the share's lock | Same OS mechanism as D1, so a killed process needs no clean-up. | Relies on each open handle getting its own lock. `live_shares` reads the JSON before the probe ([`ledger.py:190`](../../../src/hscaffold/orchestrator/credit/ledger/ledger.py#L190)), so a corrupt file blocks (follow-up). |
| A pid or heartbeat in the file | Readable by a person. | Not recorded by any worker; a pid can be reused. Open point. |

**Trade-off:** simplicity against one known failure on corrupt files.

**Revisit when:** the follow-up on corrupt share files is done.

## <a id="d3"></a>📜 D3: Size of a share

**Chosen:** the caller gives each share, held for the agent's whole life · **Where:** [`share.py:16`](../../../src/hscaffold/model/credit/share/share.py#L16) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Caller's size | The specifications do not say how large a share is, so nothing is invented (TKT-8). | T5.07 must supply sizes. |
| A fixed size chosen here | Simple. | Would invent a number the specifications do not give. |

**Trade-off:** a more demanding interface for no invented fact.

**Revisit when:** the specifications fix a share size, or T5.07 measures real use.

## <a id="d4"></a>📜 D4: Back-off after a rate limit

**Chosen:** the provider's delay, else 30 s doubling up to 10 min, a hold never moved earlier · **Where:** [`check.py:290`](../../../src/hscaffold/orchestrator/credit/check.py#L290), [`policy.py:84`](../../../src/hscaffold/model/credit/policy/policy.py#L84) · **Source:** REQ-T06-09 (Proposed), PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Doubling, reset by a grant given back | Values are those REQ-T06-09 proposes. A late answer cannot shorten a hold. | The reset rule and the step per answer are the planner's reading. |
| A fixed delay | Simpler. | Does not match REQ-T06-09's proposed back-off. |

**Trade-off:** conservative waiting over speed.

**Revisit when:** the owner confirms or changes the Proposed keys.

## <a id="d5"></a>📜 D5: A share above the whole budget

**Chosen:** refuse with `SECreditShareAboveBudgetError` · **Where:** [`check.py:174`](../../../src/hscaffold/orchestrator/credit/check.py#L174) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse at once | Such a share could never start. | The check comes after the rate-limit wait in `_decide`, which the README misdescribes (follow-up). |
| Wait for ever | No exception. | Hides a caller error. |

**Trade-off:** a loud failure over a silent hang.

**Revisit when:** budgets change at run time.

## <a id="d6"></a>📜 D6: The report's waiting state

**Chosen:** supply `CreditCheck.waiting` and `CreditWait.summary` only · **Where:** [`check.py:210`](../../../src/hscaffold/orchestrator/credit/check.py#L210), [`wait.py:168`](../../../src/hscaffold/model/credit/wait/wait.py#L168) · **Source:** PLAN.md, approved

| Option | For | Against |
| --- | --- | --- |
| ✅ State only | The report is T5.05's; this ticket does not change its code. | AC6 is met under the assumption, with no test rendering the line. |
| Wire the report now | Complete AC6. | T5.05's interface was unknown when planned. |

**Trade-off:** a follow-up to wire a WAITING line when T5.07 runs agents.

**Revisit when:** T5.07 runs agents.

## <a id="d7"></a>📜 D7: Where the models live

**Chosen:** `src/hscaffold/model/credit/` · **Where:** [`model/credit/`](../../../src/hscaffold/model/credit/) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `model/credit/` | D37 and AGENT.md put every Pydantic model in `model/`; the models import nothing above. | The roadmap row names only `orchestrator/credit/`. |
| Models beside the code | One folder. | Breaks D37. |

**Trade-off:** two folders for one feature.

**Revisit when:** never, unless D37 changes.

## <a id="d8"></a>📜 D8: The folder layout move

**Chosen:** done inside this ticket · **Where:** [`folder.py`](../../../tests/convention/scanner/name/folder.py) · **Source:** the person, 2026-12-12 (PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ In T5.14 | The person asked for it here. The credit folders are already in the new names. | The commit holds the move of every file, `LESSONS.md` and `ci.yml`, so the pull request is merged by hand. |
| A separate ticket | A small diff for the credit check. | Not what the person asked. The reason for this ticket is the person's request. |

**Trade-off:** a large, mixed commit for one consistent layout.

**Revisit when:** the decision page for the layout is written (follow-up).

## 🧐 Assumptions behind the choices

- The caller gives each share's size: supports [D3](#d3).
- The shared folder is `~/.hscaffold/credits/<provider>/`, and OS locks come from the standard library: supports [D1](#d1) and [D2](#d2).
- Back-off details, and the Proposed keys: support [D4](#d4).
- A share above the whole budget is refused: supports [D5](#d5).
- The ticket supplies the state, not the report wiring: supports [D6](#d6).
- The models are in `model/credit/`: supports [D7](#d7).
- The layout change is scope, accepted by the reviewer: supports [D8](#d8).
