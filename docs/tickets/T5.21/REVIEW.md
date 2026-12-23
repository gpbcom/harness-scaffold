# 🎫 T5.21: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.21`

## 🆕 What changed

- A workflow pack's reviewer step can list `lenses` (specifications, tests, security, performance, readability). The key is refused on any other step. When it is absent or empty, the review uses the specifications lens alone, and the dump of such a step is unchanged (D47).
- `ReviewLensChoice` reads the lenses from the project's workflow pack. `ReviewPanel` runs one read-only `ReviewAgent` per lens at the same time, at most `orchestrator.max-agents` at once, and merges their findings into one list. The engine sets each finding's lens to the lens of the reviewer that gave it.
- A confirm round runs only the lenses that still have open blocking findings, and gives each lens only its own findings. A lens that gives no verdict stops the review once every other lens has finished, and nothing is approved.
- `TicketReview` now asks the panel instead of a single reviewer. Fix rounds, the stop, the record, the note and the push gate are unchanged.
- Decision approved in the plan: the review prompts do not name their lens yet. Every lens's reviewer gets today's specifications prompt, until T6.16 releases `conf/README.md`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Three lenses: three read-only reviewers at once, counted against max-agents, one merged list | `TestLensedFullReview::test_the_reviewers_of_every_lens_run_at_once`, `TestReviewPanelLimit::test_the_lenses_run_at_once_and_never_more_than_the_limit`, `TestReviewPanelVerdict::test_the_findings_are_merged_in_assignment_order_and_set_to_the_lens_of_their_reviewer`, tests-evidences/pytest.txt | ✅ Pass |
| 2. A finding names its lens and is blocking or follow-up, and only blocking ones are fixed | `TestLensedFullReview::test_the_record_merges_the_follow_ups_of_every_lens_each_naming_its_lens`, `test_the_blocking_findings_of_two_lenses_go_to_the_fixer_in_one_round` | ✅ Pass |
| 3. A second round only confirms the fixes, and follow-ups never hold the merge | `TestLensedConfirmReview::test_the_confirm_round_runs_only_the_lenses_with_a_blocking_finding_each_with_its_own`, `test_follow_ups_of_any_round_never_hold_the_approval`, `test_a_re_run_with_open_findings_confirms_exactly_their_lenses_and_runs_no_full_review` | ✅ Pass |
| 4. The default pack runs one reviewer with the specifications lens, and the T5.09 tests pass unchanged | `TestLensedFullReview::test_the_shipped_default_pack_runs_one_reviewer_with_the_specifications_lens`, `TestReviewLensChoice::test_a_project_that_names_no_pack_gets_the_single_review_of_the_specifications`. No existing review test changed; 35409 tests pass in tests-evidences/pytest.txt | ✅ Pass |
| 5. After every lens approves, the person's code review still comes before any commit or push | `TestLensedFullReview::test_the_approval_of_every_lens_makes_no_commit_and_gives_no_push_approval`; `TicketRun` and `PushApprovalGate` are unchanged | ✅ Pass |

## 🔦 Look at first

- **Merge and error order:** `gather(return_exceptions=True)`, after which the first failure in assignment order is re-raised unchanged. Each finding's lens is overwritten with its reviewer's lens. See `src/hscaffold/module/ticket/review/panel/panel.py`, `verdict` and `assignments`.
- **Where the lenses are read in the review:** `harness()` is now read before the mode event is written, and the lenses are passed through `_ask`. See `src/hscaffold/module/ticket/review/review.py`, `review`.
- **The pack model:** the misplaced-lenses check, and the wrap serialiser that drops an empty `lenses`, which keeps the T5.15 round trips intact. See `src/hscaffold/model/engine/orchestrator/pack/step/step.py`, `validate_step` and `serialize_step`.
- **What every reviewer is told:** `src/hscaffold/conf/templates/ticket/review/full.md` still says "through the lens `specifications`" to every lens. Until the follow-up lands, a three-lens pack runs three identical reviews with different labels.
- Identity, permissions and company data isolation: not touched. No secret appears in the code, and the logs carry only lenses, modes and counts.

## 🧐 Assumptions accepted

- The `lenses` key is optional and kebab-case, limited to the five named lenses, and its absence means the specifications lens: accepted (D38, D47, REQ-T06-17).
- A confirm round runs one reviewer per lens that has an open blocking finding: accepted as the most conservative reading (TKT-8).
- Duplicate findings from two lenses are kept: accepted, since the specifications are silent on duplicates.
- A lens with no verdict stops the whole review without approving: accepted (UC-F5-06 error flow).
- A confirm finding with an unknown lens goes to the first lens: accepted, since the lens choice never gives an empty list.
- The workers' test scaffolding choices (stand-ins in their own folders, Mapping/Sequence typing, per-lens delays): accepted. They stay in the tests and keep the conventions without exemptions.

## 🔜 Follow-ups

- Name the lens in the review prompts (`{{lens}}` in `full.md` and `confirm.md`, passed from `ReviewAgent.values()`), and document the `lenses` key in `conf/README.md`, once T6.16 releases it.
- Reword the BR-F5-10 sentence of `module/ticket/README.md`: every lens runs as the reviewer agent kind, on its tier.
- In `ReviewPanel.assignments`, handle or document an empty `lenses` list in confirm mode.
- Decide whether reviewers of tickets that run at once share one global `max-agents` limit (NFR-PERF-07).
- The group-approval event row in PROGRESS.md landed inside the timings block, not the Events table (harness defect).
