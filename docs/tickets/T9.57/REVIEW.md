## Review of T9.57, round 2 (confirm fixes)

**Verdict:** Approved. Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect.

### What changed in this round
- In a group run, `--force` no longer starts a ticket whose plan is missing or not approved. The ticket stays held with the reason "The plan of <ID> is not approved.", no `PROGRESS.md` is written for it and nothing is published (UC-F5-04, BR-F5-08).
- In a group run, `--force` waits while the machine is over its limits. The ticket is held by the limit reason alone, so the group keeps polling until the limits clear (BR-F5-09).
- The README of `module/ticket` now says what the code does for `--no-pilots`, the phase gate and its refusal.

### Acceptance criteria
This round only confirms fixes, so the criteria were not checked again one by one. `tests-evidences/verdict.json` now records `passed: true`, and `pytest.txt` shows the full suite passing, including the two new tests in `tests/module/ticket/group/run/start/test_force.py`:
- `test_a_ticket_without_an_approved_plan_stays_held`: passes.
- `test_a_machine_over_its_limits_is_waited_for_and_nothing_is_forced`: passes.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.57/src/hscaffold/module/ticket/group/run/run.py`, `_overrides` (lines 319-347). The order of the branches matters: the plan check runs first, then the limit, then `rule.force`. A ticket that the assignee condition refuses keeps all its reasons in the limit branch, so it does not count as held by the limit alone. `_held_single` already takes out `PLAN_REASON` and `LIMIT_REASON` before it calls `_overrides`, so the one-ticket path is unchanged.
- `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.57/src/hscaffold/module/ticket/README.md`, lines 790-791, 808-811 and 1485. I re-read them against `_after_pilots`, `_choose`, `StartPhaseGate.reason` and `StartPhaseGate.REASON`, and they match.

### Assumptions accepted
- A forced ticket held while the machine is over its limits keeps only the limit reason, so the group waits. BR-F5-09 asks for that wait, and every reason is judged again on the next pass.

### Follow-ups
- The rewrapped README lines run past 120 characters, as their neighbours already did.
- The `--no-pilots` sentence at line 1485 could mention the cap, as line 790 does.
- The test of the machine limit waits a fixed 2 seconds for a timeout. A meter that drops below its limits after the first pass would make it quicker and would also show the start that follows.
