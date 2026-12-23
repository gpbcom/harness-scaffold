# 🎫 T7.06: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T7.06`

## 🆕 What changed

- Two new steps of `adopt` run after the scan, MERGE then REVIEW. The step registry finds them by stage, so the flow itself did not change.
- `RuleMerge` turns rules whose statements match after normalising into one rule, with all their sources and enforcers. Rules that share a (tool, setting) but have different statements are flagged with `conflicts_with` and never merged (BR-F2-05).
- In a terminal, the review shows the rules grouped by source, with `(Proposed)`, `[unenforced]` and `enforced by …` as words. The keys are c, e, r, a, d, n, s and q. Every choice is saved at once to `.hscaffold/adoption/review.yaml`, written to a temporary file that then replaces it. Unresolved conflicts are asked about until one rule is rejected. A summary the person refuses leaves the review file and exits with code 130.
- Without a TTY, nothing is asked and no file is written. Decisions are read from the file. Undecided rules, and confirmed rules still held by a conflict, stay out, and a line says how many are waiting.
- `ReviewDecision` refers to a rule by id plus the statement as extracted. A saved decision whose statement no longer matches is ignored, so that rule is asked about again.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A rule from two sources is shown once with both | `test_merge.py::test_one_rule_found_by_two_sources_becomes_one_rule_with_both_sources`, `test_view.py::test_a_rule_with_two_sources_is_shown_once_citing_both` | ✅ Pass |
| 2. A rejected rule is not in the result | `test_interactive.py::test_a_rejected_rule_is_not_in_the_accepted_rules`, `review/step/test_step.py::test_only_the_accepted_rules_stay_in_the_state_and_a_rejected_rule_is_gone` | ✅ Pass |
| 3. No TTY: the undecided rule stays proposed and out, and the waiting count is printed | `test_unattended.py::test_undecided_rules_wait_and_nothing_is_asked_or_written`, `review/step/test_step.py::test_a_run_that_is_not_interactive_succeeds_and_keeps_only_the_decided_rules` | ✅ Pass |
| 4. Resume: saved decisions are shown and only undecided rules are asked about | `test_interactive.py::test_the_saved_decisions_are_shown_and_only_the_undecided_rules_are_asked_about`, `test_resume.py` | ✅ Pass |
| 5. An edit keeps the original statement and the source | `test_interaction.py::test_an_edit_keeps_the_original_statement`, `test_interactive.py::test_an_edited_rule_is_accepted_with_its_new_statement` | ✅ Pass |
| 6. An unenforced rule carries the word | `test_view.py::test_an_unenforced_rule_is_marked_in_words` | ✅ Pass |
| 7. A conflict is flagged, never merged, and must be decided | `test_interaction.py::test_an_unresolved_conflict_is_asked_about_until_one_is_rejected`, `test_interactive.py::test_a_conflict_is_resolved_before_the_summary_question` | ✅ Pass |
| 8. An empty edit is refused and the message says what is allowed | `test_interaction.py::test_an_empty_edit_is_refused_then_a_valid_one_is_taken` | ✅ Pass |
| 9. An invalid file names the field and the line and is not overwritten | `test_file.py::test_an_invalid_file_is_refused_and_left_unchanged`, `test_unattended.py::test_an_invalid_review_file_raises_and_is_left_untouched` | ✅ Pass |
| 10. A refused summary installs nothing, keeps the review and exits with code 130 | `review/step/test_step.py::test_a_refused_summary_cancels_with_130_and_keeps_the_review_file` | ✅ Pass |

All gates pass in `tests-evidences/verdict.json`: ruff, ruff format, mypy, and the full pytest suite (24541 passed). The tests use real files and a real console, with no mocks.

## 🔦 Look at first

- How the conflict round ends, and what counts as accepted or waiting: `src/hscaffold/module/adoption/review/interaction/interaction.py` (`ask`) and `src/hscaffold/module/adoption/review/ledger/ledger.py` (`unresolved_conflicts`, `accepted`, `waiting`).
- Line numbers and the no-overwrite promise of the review file: `src/hscaffold/module/adoption/review/file/file.py` (`_decision`, `FIELD_BY_ERROR`, `write`).
- Keeping secrets out: statements are never logged, and an edited statement or saved statement holding a secret is refused (`interaction/statement.py`, `model/module/adoption/review/decision/decision.py`). There is no company data in this tool.
- The merge key: `src/hscaffold/module/adoption/review/merge/merge.py`. Merging uses the normalised statement, and a shared (tool, setting) with a different statement is flagged as a conflict.

## 🧐 Assumptions accepted

- The waiting-items key and field name: accepted (D38).
- How the review file locates errors, line by line: accepted, it meets AC 9.
- A conflict pair is resolved by rejecting one rule; 's' acts like 'n' in a conflict round: accepted.
- The '(x)' marker instead of '[x]', which is Theme's FAILED marker: accepted, with a follow-up.
- `conflict_line` accepting ids: accepted, with a follow-up.
- The ticket's own assumptions: accepted as the conservative reading of Proposed items. These are exit code 130, nothing installed without a decision, confirm-by-group as the only bulk action, and no merge or split by hand.

## 🔜 Follow-ups

- The conflict-round warning shows `(unknown)` citations. Pass the rules, not their ids.
- Bring the '(x)' marker and S-F2-02's '[x]' into line.
- After Ctrl+C, the flow says "Nothing was written" although review.yaml may hold saved decisions.
- The empty-review line and the summary question promise an installation that T7.07 has not built yet.
- The merge key can flag false conflicts when the same setting is worded differently. Look at it again after T7.02 to T7.04.
- Use `match`/`case` in `ReviewLedger.apply`, build the '200' in the refusal lines from the constant, and split rule rows on terminals narrower than 80 columns.