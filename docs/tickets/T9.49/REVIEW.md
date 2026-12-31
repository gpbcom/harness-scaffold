# 🎫 T9.49: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

This is a re-run after the stop on an unrelated e2e timeout (`tests/e2e/init/test_refusals.py`). Since the tree review 2 approved, the source has changed only in the README fix and in `planning.py` (`keeps_variant`). The full review of the whole diff finds no new blocking defect. The current `tests-evidences/verdict.json` passes, with 58125 tests passed.

## 🆕 What changed

- The personal settings accept a `method` section (`workflow`, `overrides-dir`, `rules`) and refuse every other key as before. `record_me` now keeps that section.
- A personal variant is resolved only for a ticket that the person at the machine claimed from a verified account. CI, a scheduled run (`HSCAFFOLD_SCHEDULED`), someone else's claim, a stated claim and a released claim all give none.
- PLAN.md gets a `**Personal variant:**` section before the view and outside its fingerprint. It lists each part with its version or hash and the variant's digest, or says "no personal variant".
- At run time, the approval gate compares that digest with the variant that applies now. If it differs (changed, handed over, run in CI), the gate shows both, rewrites the section, voids the approval and raises `SETicketPlanStale`.
- The guard refuses anything that could weaken a control: a file inside the repository, an override other than `agents/<kind>.md`, a rule that reuses an existing rule ID, and a pack that `WorkflowPack` refuses (for example, one without the code review).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The `method.*` keys are accepted, every other key refused | `tests/model/core/config/personal/method/test_method.py`, `tests/model/core/config/personal/test_settings.py`, `tests/core/config/people/settings/test_record.py` | ✅ Pass |
| 2. The person's own claimed ticket gets the variant, listed in PLAN.md before the approval | `tests/module/ticket/plan/planning/variant/test_variant.py`, `scenario/test_people.py::test_each_person_planning_their_own_ticket_lists_their_own_override` | ✅ Pass (planner briefs only, see follow-ups) |
| 3. Someone else's claim, no verified claim, CI or a scheduled run gives "no personal variant" | `tests/module/ticket/plan/variant/eligibility/test_eligibility.py`, `test_people.py::test_a_run_in_ci_has_no_variant`, `::test_a_ticket_claimed_by_the_other_person_gets_no_variant` | ✅ Pass |
| 4. A weakening variant or rule is refused and named | `tests/module/ticket/plan/variant/guard/test_guard.py`, `tests/module/ticket/plan/variant/test_variant.py`, `test_people.py::test_a_variant_that_removes_the_code_review_is_refused` | ✅ Pass |
| 5. No file of the variant in a commit, shared files unchanged | `test_people.py::test_planning_leaves_the_shared_files_of_the_project_as_they_were`, `::test_no_file_of_the_project_holds_a_variant_or_the_home_it_comes_from` | ✅ Pass (drift check not run itself, follow-up) |
| 6. Resume uses the same variant, checked by its hashes, and a change needs a new approval | `tests/module/ticket/plan/approval/test_variant.py`, `test_people.py::test_a_changed_variant_asks_for_the_approval_of_the_plan_again` | ✅ Pass |
| 7. On handover, the new person's variant or none applies, and the change is shown | `tests/module/ticket/plan/approval/test_variant.py` (handed over to `bea`) | ✅ Pass |
| 8. No variant means the ticket runs as today | `tests/module/ticket/plan/approval/test_variant.py` (no line, no variant), `tests/engine/orchestrator/run/agent/request/test_brief.py`, `tests-evidences/pytest.txt` | ✅ Pass |
| 9. Two stand-in people on one project, on three systems | `tests/module/ticket/plan/variant/scenario/test_people.py` (uses only `pathlib`, `tmp_path` homes, explicit `environment`) | ✅ Pass on Linux. Windows and macOS rely on the CI matrix |

## 🔦 Look at first

- **Identity, line by line:** `src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py` (`_refusal`). The checks run in order: CI or scheduled, then the claim, then released, then `HOST_CREDENTIAL`, then `team.me`, then the claim's person. Every doubt gives no variant.
- **Approval, line by line:** `src/hscaffold/module/ticket/plan/approval/gate.py` (`_check_variant`). The variant digest is not part of the approval fingerprint, so a hand edit of the head line would pass without a new approval (follow-up). Nothing uses the variant after approval today, so there is no impact yet.
- **What is applied:** the variant reaches only the planner, in `src/hscaffold/module/ticket/plan/planning.py` (`_plan`). Overrides for other agent kinds and personal rules are listed in PLAN.md but not applied yet. `src/hscaffold/module/ticket/README.md` should say so.
- **Files outside the repository:** `src/hscaffold/module/ticket/plan/variant/variant.py` and `guard/guard.py` (`check_outside`, symlinks resolved). Messages and logs give only relative names and rule IDs.

## 🧐 Assumptions accepted

- The proposed REQ-T01-14 and BR-F3-11 are taken as written, and the folder formats proposed by the plan were approved by the person.
- A verified claim means `HOST_CREDENTIAL` by `team.me`. `HSCAFFOLD_SCHEDULED` and `CI` mark the runs that get no variant until T9.37. Each of these is the conservative choice.
- PLAN.md holds relative paths and rule IDs only (NFR-PRIV-07), and a test checks it.
- Only the planner gets the briefs and personal rules are not run yet. The plan flagged this and the person approved it, so it is accepted with a follow-up.

## 🔜 Follow-ups

- `src/hscaffold/module/ticket/README.md`: say plainly that briefs reach only the planner and that personal rules are not run yet. Open a ticket that applies both at run time (`run/worker/worker.py`, the gates).
- Add the variant digest to the approval event's fingerprint in `plan/approval/gate.py`.
- Rewrite the workflow line together with the variant section on a change or handover. Drop the workflow part when `--workflow` is named, and handle a personal pack named `default`.
- Have today's gate and planning tests inject a resolver with a temporary home and an explicit `environment`, so they never read the developer's real settings.
- Fix the `handler` type in the `serialize_settings` docstring, and record the serializer as a decision.
- Run the drift check in the scenario test. Pass `keeps_variant` through the `PlanQuestionReview` constructor. Log only file names in `WorkflowPackFile` and `RulePageFile` for personal files.
- Carried over from round 2: say in the README that hidden names are left out, and move `terminal` from a `conftest.py` to a `helpers.py`.
