# 🎫 T5.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Two tickets that share a source file never run together, and two that share only mergeable files run at once in their own worktrees (AC1 to AC3 of [TICKET.md](TICKET.md), D52).
- A done ticket is skipped and a second run starts nothing twice (AC5, AC6 of [TICKET.md](TICKET.md); TKT-23).
- A language pack that declares no mergeable file keeps the lock on its manifest (AC9 of [TICKET.md](TICKET.md)); `mergeable_files()` is optional and a Proposed name (I-T02-01).
- Data goes in YAML, not in Python, and an enum selects behaviour ([`AGENT.md`](../../../AGENT.md), "Data and enums").
- T7.01 held `extension/pack/python/python.py` while this ticket ran, so the pack files could not be edited here ([PLAN.md](PLAN.md), summary).
- A page of the specifications or the interface docs must match the code (TKT-29, [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the packs' mergeable lists live | Data in `app.yaml`, read by the base class | A list in `python.py` and `typescript.py` | The lists are far from each pack's code |
| [📜 D2](#d2) | How `mergeable_files()` joins the pack interface | Non-abstract, not in `OPERATIONS` | An abstract operation | A pack can silently declare nothing |
| [📜 D3](#d3) | A done ticket given on its own | Left out before any run | Let `TicketRun` find a complete journal | An extra start-rule call on the one-ticket path |
| [📜 D4](#d4) | The language-pack interface page after the new method | Fix the page | Remove the method from `pack.py` | None beyond the edit |
| [📜 D5](#d5) | A finished but unmerged prerequisite | Hold the ticket if they share a mergeable file | Start it at once | A ticket waits for a merge |
| [📜 D6](#d6) | How a list file is merged | Keep the lines both sides added to the base | Take one side whole | A changed base line is refused |

## <a id="d1"></a>📜 D1: Where the packs' mergeable lists live

**Chosen:** `mergeable-files` keys of `app.yaml`, read by `LanguagePack.mergeable_files` · **Where:** [`src/hscaffold/extension/pack/pack.py:106`](../../../src/hscaffold/extension/pack/pack.py#L106), [`src/hscaffold/conf/app.yaml:6939`](../../../src/hscaffold/conf/app.yaml#L6939) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Data in `app.yaml` | AGENT.md puts data in YAML catalogues; T7.01 holds `python.py`, so no pack file changes; one base-class method serves both packs | The list is not beside the pack's code |
| Override `mergeable_files` in each pack | The list sits with the pack | Needs `python.py`, held by T7.01; hard-coded data |

**Trade-off:** the lists are data, so a new pack adds a YAML entry and no code.

**Revisit when:** a pack needs a list computed at run time.

## <a id="d2"></a>📜 D2: How `mergeable_files()` joins the pack interface

**Chosen:** a concrete method returning data, not in `OPERATIONS` · **Where:** [`src/hscaffold/extension/pack/pack.py:106`](../../../src/hscaffold/extension/pack/pack.py#L106) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional, empty by default | I-T02-01 states it optional and empty by default (AC9); a pack written before it still passes the registry's check | A pack cannot be forced to declare its list |
| Abstract operation in `OPERATIONS` | Every pack must state its list | Breaks packs written before; contradicts I-T02-01 |

**Trade-off:** the contract test ([`tests/contract/language/pack/contract.py:152`](../../../tests/contract/language/pack/contract.py#L152)) checks what a pack does declare.

**Revisit when:** I-T02-01 moves from Proposed to confirmed and makes the operation required.

## <a id="d3"></a>📜 D3: A done ticket given on its own

**Chosen:** `_held_single` leaves a done ticket out and `run` ends with `SUCCESS` · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:204`](../../../src/hscaffold/module/ticket/group/run/run.py#L204) · **Source:** reviewer, round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Judge first and leave a done ticket out | AC5 and BR-F5-08: a done ticket is skipped; the left-out line is the same as for a group | One more `judge` on the one-ticket path |
| Hand it to `TicketRun`, which does nothing on a complete journal | No new code | A merged ticket would still build a run; the review found it |

**Trade-off:** a ticket in review still goes to `TicketRun`, because its journal, not the start rule, resumes it.

**Revisit when:** `TicketRun` itself refuses a done ticket.

## <a id="d4"></a>📜 D4: The language-pack interface page after the new method

**Chosen:** update the page · **Where:** [`docs/technical/interfaces/language-pack.md:51`](../../../docs/technical/interfaces/language-pack.md#L51) · **Source:** task K26

| Option | For | Against |
| --- | --- | --- |
| ✅ Fix the page | The ticket delivers the method and the start rule uses it | None found |
| Remove the method from `pack.py` | Page unchanged | Breaks the start rule and AC9 |

**Trade-off:** none beyond the edit.

**Revisit when:** I-T02-01 renames the Proposed operation.

## <a id="d5"></a>📜 D5: A finished but unmerged prerequisite

**Chosen:** hold the ticket when it shares a mergeable file with the unmerged prerequisite · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:107`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L107) · **Source:** PLAN.md assumption (Proposed in BR-F5-08)

| Option | For | Against |
| --- | --- | --- |
| ✅ Hold until merged | BR-F5-08 states it (Proposed); no merge conflict on the shared file | The ticket waits although the file is mergeable |
| Start at once | More tickets in parallel | Not what BR-F5-08 states |

**Trade-off:** parallelism is given up for safety of the merge.

**Revisit when:** the owner confirms or changes BR-F5-08.

## <a id="d6"></a>📜 D6: How a list file is merged

**Chosen:** keep the lines both sides added to the common base, and take the development text for a generated file · **Where:** [`src/hscaffold/module/ticket/group/merge/merge.py:71`](../../../src/hscaffold/module/ticket/group/merge/merge.py#L71) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep both sides' insertions | AC2: the manifest holds the lines of both tickets once merged | Refuses when a base line was changed or removed (`SETicketGroupMergeConflict`) |
| Take one side whole | Simple | Loses the other ticket's lines |

**Trade-off:** edits to existing manifest lines still need a person.

**Revisit when:** a pack's list file needs line edits and not only additions. The reason for not using Git's own merge is not recorded, so it is an open point.

## 🧐 Assumptions behind the choices

- UC-F5-09, BR-F5-08, FL-F5-03 and I-T02-01 are Proposed and kept as worded: supports [D2](#d2) and [D5](#d5).
