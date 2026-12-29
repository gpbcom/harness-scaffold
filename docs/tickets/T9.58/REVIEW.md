## Review of T9.58, round 2 (confirm fixes)

**Verdict:** approved. The one blocking finding from round 1 is fixed, and the fix adds no new blocking problem.

### What changed since round 1
- The fix changed only documentation and evidence, no code or tests. It rewrote three rows of the `board-gantt` table in `src/hscaffold/conf/README.md` and step 7 ("The calibration") of `src/hscaffold/module/ticket/README.md`.
- The tests-evidences were run again. `verdict.json` passes: onto develop, ruff check, ruff format and mypy are all clean.

### The previous finding, checked against the code
| Statement | Code | Result |
| --- | --- | --- |
| `calibration-min-tickets` is the fewest measured tickets of one size for that size to take their median. A size with fewer takes its estimate times the phase ratio. | `module/ticket/schedule/calibration/calibration.py`, the `by_median` branch in `calibrate` | Correct |
| `unlocked-lanes` is the lane count of the extra `unlocked` scenario, which ignores the area lock. | `module/ticket/schedule/plan/plan.py:202` and `:219` (`lock=False`) | Correct |
| `calendar-days` counts working days, Monday to Friday. | `module/ticket/schedule/day/day.py:31-44` (`weekday() < 5`), called at `plan.py:220` | Correct |
| Step 7: the minimum applies per size, and only a phase with no measured merged ticket is refused. | `calibration.py`, `SETicketScheduleCalibrationError` when `estimated` is 0 | Correct, with one caveat (see the follow-up) |

`readmes.py check` reports nothing for either README.

### What to look at first
Nothing new touches identity, permissions or company data: the fix is prose only.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- Step 7 says "only a phase with no measured merged ticket is refused". `calibrate` also refuses a phase that is not in the graph, or whose facts cannot be read (`SETicketSchedulePhaseError`). A small wording fix would cover this, and it does not hold the merge.
