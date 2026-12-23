# 🎫 T5.23: Review note

**Verdict:** ✅ Approved (confirm fixes, round 2) · **Branch:** `feature/T5.23`

## 🆕 What changed

- `TicketPlanning.plan` now claims the ticket (`require`) before the ticket-writer opens it. A ticket held by someone else stops with `SETicketAssigneeHeld` before any agent starts.
- When the claim has nowhere to write yet (plain Git, a tool with no assignee field, no board item, no `TICKET.md`), it is still confirmed and recorded. `write_line` then writes the `**Assignee:**` line once the page has been opened. Nothing is refused and nothing is asked twice.
- A later run finds the recorded claim of the person in the claims file and keeps the ticket, so it is not asked again and the line still gets written.
- The README's claim flow, its diagram and its method table now say what the code does.

## ☑️ Acceptance criteria

Only the criteria the two previous blocking findings touched were checked again. The others were judged in round 1, and the full suite still passes (`tests-evidences/pytest.txt`: 33736 passed).

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Assignee written before the planner starts | `test_a_ticket_with_no_page_is_claimed_and_its_line_written_once_the_page_is_there`, `tests-evidences/pytest.txt` | ✅ Pass |
| 4. A ticket of someone else starts no agent | `test_a_ticket_with_no_page_held_by_another_person_on_the_board_calls_no_agent` (no ticket-writer or planner prompt, no `TICKET.md`) | ✅ Pass |
| 7. On plain Git the claim is not refused | `test_a_ticket_with_no_page_is_claimed_and_its_line_written_once_the_page_is_there`, `test_a_later_run_of_the_flow_keeps_the_recorded_claim_and_writes_its_line` | ✅ Pass |
| 9. A group is claimed after one confirmation | `test_on_plain_git_unopened_tickets_are_claimed_once_and_each_page_holds_the_line` (one `Confirm?`, every ticket planned, every page holds the line) | ✅ Pass |
| Checks | `tests-evidences/verdict.json`, `mypy.txt`, `ruff-check.txt`, `ruff-format.txt` | ✅ Pass |

## 🔦 Look at first

- **Order of the claim and the opening** (identity, permissions): `src/hscaffold/module/ticket/plan/planning.py`, lines 251-259. `require` comes before `TicketOpening`, then `write_line`.
- **A recorded claim counts as held** (identity): `src/hscaffold/module/ticket/assignee/assignee.py`, `_recorded` and the page branch of `_read`. Only a live claim by the same verified person counts, and the board's assignee still wins whenever the tool has one.
- **The line written later** (`write_line`, and `_claim` for an item of `None`): `src/hscaffold/module/ticket/assignee/assignee.py`. It does nothing while the page is missing and never raises.

## 🧐 Assumptions accepted

- A claim with no page yet is recorded, and its line is written right after the opening: accepted. It is confirmed before any agent starts and is on the page before the planner reads it (BR-F5-11).
- A live claim of the person in the local claims file counts as holding a ticket whose page has no line: accepted. It is the only local record on plain Git, and it lets a re-run continue (TKT-11, TKT-23).

## 🔜 Follow-ups

- The state of `TicketAssignee` is shared across the concurrent plans of a group. This is safe only while `ensure` stays synchronous: make that explicit or remove the shared state.
- Add a test where the claim was released: the ticket is unassigned again.
