# 🎫 T5.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

No worker reported a decision, so every section below comes from the assumptions of [PLAN.md](PLAN.md), the review in [REVIEW.md](REVIEW.md) or the diff. Where the reason for a choice is not written anywhere, it is said to be an open point.

## ⛓️ Constraints

- A plan is never built before the person writes the approval, and an approved plan keeps its approval (BR-F5-01, acceptance criteria 4 and 5 of [TICKET.md](TICKET.md)).
- A ticket states nothing the specifications and the roadmap do not state (BR-F5-06, criteria 1, 2, 3 and 6 of [TICKET.md](TICKET.md)).
- Typer only in `command/`, a command class holds no logic, models are Pydantic in `model/` that never log, one class per file, at most five Python files per folder ([`AGENT.md`](../../../AGENT.md)).
- A failed check or a stopped run exits 1 and invalid input exits 2 ([I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- The plan's json block must validate with the task graph of T5.01 and the agents run through the contract of T5.02 (assumption of [PLAN.md](PLAN.md)).
- `harness.yaml` refuses unknown keys, and `tickets.folder` is Proposed ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How an edit of an approved plan is detected | Fingerprint of the task graph in [`PLAN.md`](PLAN.md) and in the approval event | Trust the status line alone | A deliberate forgery is not stopped, and a later `PlanTask` field makes old plans stale |
| [📜 D2](#d2) | Who writes the files | The engine, with read-only agents | The agents write in the ticket's folder | A structured answer to validate |
| [📜 D3](#d3) | What `ticket run` does | Only the gate, exit 1 on an approved plan | Run the plan | The command cannot run anything until T5.07 |
| [📜 D4](#d4) | A plan awaiting approval, planned again | Show it again, never replace it | Replace it | No way to re-plan until `--replace` exists |
| [📜 D5](#d5) | Where the command lives | `command/ticket/ticket.py` | `command/ticket.py` as the roadmap row says | A path that differs from the row |
| [📜 D6](#d6) | Where a refused draft goes | `TICKET.md.rejected` in the ticket's folder | Beside the folder | A file left in the folder |
| [📜 D7](#d7) | Folders of tickets and specifications | Constants of `TicketFlow` | A `tickets.folder` key | Not configurable |
| [📜 D8](#d8) | The ticket check | Its own module | The checks of T3.07 | Duplicated logic |
| [📜 D9](#d9) | What the approval event records | The time and the fingerprint, no name | The approver's name | Nobody can tell who approved |
| [📜 D10](#d10) | Which items are looked up in a row | Items with an ID of their own | Every name, capabilities included | A capability name is not checked |
| [📜 D11](#d11) | The planner's refused answer | Send it back once | Fail at the first refusal | A second agent call, up to 1800 s |

## <a id="d1"></a>📜 D1: How an edit of an approved plan is detected

**Chosen:** a SHA-256 of the canonical task graph is written in [`PLAN.md`](PLAN.md) and recorded in the approval event; each check compares them · **Where:** [`src/hscaffold/module/ticket/plan/file.py:151-163`](../../../src/hscaffold/module/ticket/plan/file.py#L151-L163), [`file.py:303-320`](../../../src/hscaffold/module/ticket/plan/file.py#L303-L320), [`src/hscaffold/module/ticket/plan/approval/gate.py:143-151`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L143-L151) · **Source:** review, blocking finding of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Fingerprint in both files | Catches an edit of the block and the view together, which the first version missed; the approval stays a plain Markdown line (UC-F5-03) | A person who computes it again passes; every field counts, `files` and defaults included |
| Compare the view with the json block only | No new line in [`PLAN.md`](PLAN.md) | Both edited together pass, which the review refused |
| Sign the approval | Would stop a forgery | The approval is a plain Markdown line by design; no key exists in this ticket |

**Trade-off:** it stops an edit, not a forgery, and the limit is in the docstring of `TicketPlanFile`. A new field in `PlanTask` makes every plan stale, which fails on the safe side.

**Revisit when:** T5.07 lets a fixer add a file to a task (BR-F5-01 says the approval stays), or the guards of T8 exist. See the follow-ups of [EXPLAIN.md](EXPLAIN.md).

## <a id="d2"></a>📜 D2: Who writes the files

**Chosen:** the ticket-writer and the planner run read-only and return a structured answer; the engine writes every file · **Where:** [`src/hscaffold/module/ticket/opening/agent/agent.py:88`](../../../src/hscaffold/module/ticket/opening/agent/agent.py#L88), [`src/hscaffold/module/ticket/opening/opening.py:310`](../../../src/hscaffold/module/ticket/opening/opening.py#L310) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Read-only agents | The more conservative option (TKT-8); the engine controls the status line, the fingerprint and the rendered view | The answer must be validated and sent back when refused |
| Agent writes in the folder | UC-F5-01 allows it | An agent could write the approval line or a page the check has not seen |

**Trade-off:** more engine code for a plan the agent cannot approve itself.

**Revisit when:** the guards of T8 refuse an approval line written by an agent.

## <a id="d3"></a>📜 D3: What `ticket run` does

**Chosen:** only the gate, which exits 1 even on an approved plan · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:154-170`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L154-L170) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Gate only | Criterion 5 is met; running and integrating is T5.07 (out of scope in [TICKET.md](TICKET.md)) | The command exits 1 on a good plan until T5.07 |
| Run the plan | Complete command | Out of scope, and the run needs worktrees and integration |

**Trade-off:** a visible dead end for the person, said in plain words by the command.

**Revisit when:** T5.07 is built.

## <a id="d4"></a>📜 D4: A plan awaiting approval, planned again

**Chosen:** `ticket plan` shows it again and replaces nothing; an approved plan raises · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:236-246`](../../../src/hscaffold/module/ticket/plan/planning.py#L236-L246) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Show it | Running twice does nothing twice; no plan the person is reading is lost | No way to re-plan |
| Replace it | Re-planning is easy | `--replace` is Proposed, and a plan under review could vanish |

**Trade-off:** a person who wants a new plan deletes the file. This also causes the third follow-up of [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** `--replace` is specified.

## <a id="d5"></a>📜 D5: Where the command lives

**Chosen:** [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ A sub-folder | The command folder already holds five Python files; T3.01 did the same for the rule command | The roadmap row names `command/ticket.py` |
| `command/ticket.py` | Matches the row | Breaks the five-file rule (`files-per-folder`) |

**Trade-off:** a path that differs from the roadmap row. **Revisit when:** the row is corrected.

## <a id="d6"></a>📜 D6: Where a refused draft goes

**Chosen:** `TICKET.md.rejected` in the ticket's folder, and an existing page that fails its check is written again after its text is kept there · **Where:** [`src/hscaffold/module/ticket/opening/opening.py:302-309`](../../../src/hscaffold/module/ticket/opening/opening.py#L302-L309) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ In the folder | Its relative links resolve from there | UC-F5-01 says beside the folder |
| Beside the folder | Follows UC-F5-01 | The links would not resolve |

**Trade-off:** one more file in the folder, but never a [`TICKET.md`](TICKET.md) that fails. **Revisit when:** UC-F5-01 is confirmed.

## <a id="d7"></a>📜 D7: Folders of tickets and specifications

**Chosen:** constants ([`src/hscaffold/module/ticket/flow.py:36-37`](../../../src/hscaffold/module/ticket/flow.py#L36-L37)), and the roadmap folder in [`roadmap.py:45-46`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L45-L46) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Constants | `tickets.folder` is Proposed and `harness.yaml` refuses unknown keys | A project cannot move them |
| A new key | Configurable | Not specified, would be an invented fact (TKT-8) |

**Revisit when:** `tickets.folder` is accepted.

## <a id="d8"></a>📜 D8: The ticket check

**Chosen:** [`TicketCheck`](../../../src/hscaffold/module/ticket/opening/check/check.py#L14) in this ticket's own module · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Own check | T3.07 is not committed, so its interface is unknown | Logic that T3.07 may also hold |
| Checks of T3.07 | One place | Cannot be used yet |

**Revisit when:** T3.07 is committed; merge the two checks then.

## <a id="d9"></a>📜 D9: What the approval event records

**Chosen:** the time and the fingerprint, with no approver · **Where:** [`gate.py:151`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L151) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ No name | Who may approve belongs to the team capability (BR-F9-02, BR-F9-03) | Nothing tells who wrote the line |
| A name | Traceability | The name would come from `git config`, which TKT-36 refuses as a source |

**Trade-off:** accepted by the reviewer for this ticket. **Revisit when:** T5.07 builds on the gate: it should wait for these guards.

## <a id="d10"></a>📜 D10: Which items are looked up in a row

**Chosen:** only items with an ID of their own: use cases, flows, rules, entities, screens, requirements, interfaces, non-functional requirements, decisions and questions · **Where:** [`src/hscaffold/module/ticket/opening/item/index.py:32`](../../../src/hscaffold/module/ticket/opening/item/index.py#L32) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Items with an ID | A capability name such as F5 cannot be told from ordinary text safely | An unknown capability is not refused |
| Every name | Complete | False refusals on ordinary text |

**Revisit when:** a row cites capabilities in a form that can be told apart.

## <a id="d11"></a>📜 D11: The planner's refused answer

**Chosen:** the answer is sent back once with the reason, then the command raises · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:62`](../../../src/hscaffold/module/ticket/plan/planning.py#L62), [`planning.py:187-204`](../../../src/hscaffold/module/ticket/plan/planning.py#L187-L204) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Two answers (`ANSWERS_MAX`) | A graph with one error is common and the reason is given back to the planner | A second call, which may take up to 1800 s (`TIMEOUT_S`) |
| Fail at the first refusal | Cheapest | The person runs the command again |

**Open point:** no worker or page gives the reason for two rather than another number, and no measurement was made.

## 🧐 Assumptions behind the choices

- The fingerprint catches an edit, not a forgery: supports [D1](#d1).
- No approver name, and an approval line written by an agent is not refused: supports [D2](#d2) and [D9](#d9).
- `ticket run` is only the gate: supports [D3](#d3).
- The layout of the error messages was approved by the person on 2026-12-17 10:38 ([PROGRESS.md](PROGRESS.md)): supports every `raise` of the flows.
