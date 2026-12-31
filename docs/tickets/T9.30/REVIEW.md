# 🎫 T9.30: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T9.30`

## 🆕 What changed

- Each ticket run now has its own notification key (a uuid4 made at the journal's LAUNCH event). A later failure, stop or code review of the same ticket is told again, and the same moment of one run is told only once.
- plan-to-approve is keyed on the digest of the plan's task graph. The same plan written twice is told once, and a changed plan is told again.
- run-stopped is sent only by a run whose `initialize` finished. A run refused by a gate (plan not approved, missing tool, push still awaiting review, a missing brief path) sends nothing.
- The moments table of `src/hscaffold/module/ticket/README.md` gains a "Told once per" column and a line saying that refused runs send nothing. I re-read both against the code and they are accurate.

## ☑️ Acceptance criteria

The round-1 criteria are unchanged. This round only confirms the one blocking finding.

| Criterion | Evidence | Result |
| --- | --- | --- |
| REQ-T06-25: each moment that needs the person is sent, once per moment | `tests/module/ticket/run/run/notify/test_notify.py`: `test_two_failing_runs_of_one_ticket_each_send_the_failure`, `test_two_runs_reaching_the_push_gate_each_send_the_code_to_review`, `test_a_run_refused_by_the_plan_gate_sends_nothing`, `test_a_run_refused_because_the_push_awaits_its_review_sends_nothing_more`; `tests/module/ticket/plan/planning/notify/test_notify.py::test_a_plan_awaiting_approval_is_sent_once` | ✅ Pass |
| Checks | `tests-evidences/verdict.json` (passed), `tests-evidences/pytest.txt` (54594 passed), ruff, mypy | ✅ Pass |

## 🔦 Look at first

- Where the moment key is made and where `started` is set, against the gates in `initialize`: `src/hscaffold/module/ticket/run/run.py` (`initialize`, `close`, `_notify`).
- The plan moment: `src/hscaffold/module/ticket/plan/planning.py` (`moment=plan.digest()`).
- No company data, permission or secret is involved. The moment key is a random hex string and carries nothing sensitive.

## 🧐 Assumptions accepted

- The stop is keyed on `started` rather than `passed`: accepted. It is stricter, and it also keeps a push-awaiting refusal from pinging the person.
- plan-to-approve is deduplicated by the digest of the task graph: accepted. This matches "sent once per moment".

## 🔜 Follow-ups

- Add a planning test showing that a changed task graph sends a second plan-to-approve.
- Consider making `moment` a required argument of `TicketMomentNotifier.notify`, so that no future caller falls back to one id per ticket.
- A run cancelled after the gate but before `initialize` returns sends no run-stopped. Set `started` earlier, or document the gap.
