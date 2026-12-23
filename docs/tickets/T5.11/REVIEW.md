## 🔍 Review of T5.11 (confirm fixes, round 1, continued)

**Verdict:** Approved. Both previous blocking findings are fixed, and the fix diff adds no blocking defect.

Note: the relayed user request ("Resume.") was for the coordinator, not for this review. I acted only on my brief and changed no file.

### What changed in this round
- **A done ticket given on its own is no longer run.** In the one-ticket path, `TicketGroupRun._held_single` now handles a `DONE` verdict from the start rule (merged, or finished with its push approved): it records the ticket as left out and `run()` ends with `SUCCESS` without building a run. A ticket in `REVIEW` still goes to `TicketRun`, which does nothing on a complete journal.
- **The command README no longer claims issue references.** `approve REFS` now lists tickets, epics and phases only, and says that issue references (UC-F5-09) are not resolved yet.

### Acceptance criteria touched by the fixes
| Criterion | Evidence | Result |
| --- | --- | --- |
| AC5, done tickets are left out (BR-F5-08) | `tests/module/ticket/group/run/test_run.py::test_one_merged_ticket_is_left_out_and_not_run`, `::test_one_finished_ticket_is_left_out_and_not_run`; `docs/tickets/T5.11/tests-evidences/pytest.txt` (24009 passed) | Met |
| READMEs say what the code does (TKT-29) | `src/hscaffold/command/README.md`, the `approve REFS` bullet | Met |

The other criteria were judged in the earlier full review and this round did not change them.

### What to look at first
- `src/hscaffold/module/ticket/group/run/run.py`, `_held_single` and `run()`: the `DONE` early return. It returns True and reuses `_leave_out`, so the left-out line is printed and `exit_code` is `SUCCESS`. Nothing touches identity, permissions or another project's data.
- `tests/module/ticket/group/run/test_run.py`: both new tests use the real start rule. One uses a real merge commit and one a real push line (`approve_push`), with the stand-in worker as the only test double.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- The summary line of the `_held_single` docstring does not mention the done case yet.
- One line of the rewrapped `approve REFS` bullet is longer than 120 characters.
