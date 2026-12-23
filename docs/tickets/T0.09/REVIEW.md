## 🔍 Review of T0.09 (round 2, confirm fixes)

**Verdict:** approve. Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect.

### What changed since round 1
- `LineWrapper.wrap` takes a new `keep` argument. The kept text is glued with a private-use character before the line is split and restored afterwards, so a badge (an icon or marker and its word) is never broken and moves whole to the next line when it does not fit.
- `ProgressTracker` passes the badge as `keep` on its plain start line and on its end line, in rich and in plain mode.
- The plain marker check in the screen snapshots is strict again: exactly one space between the marker and its word. The plain progress snapshot at 40 columns was regenerated and now reads `step 1/3 Claude Code (project):` followed by `  [ok] done, 38 files, 0.2 s`.
- The terminal README now matches the code:
  - `ChoicePrompt` takes a choice typed by its value, ignoring case, shown as `(a/b/c)`.
  - Only `MultipleChoicePrompt` numbers its choices.
  - `end_step` ends a step as done, failed or skipped.
  - The tracker refuses an advance when no step is running and a step begun while another runs. The claim about advancing past the total is gone.
  - The heading now says "decided in one place".

### Acceptance criteria touched by the fixes
- **AC8 (an icon or marker stays on one line with its word at 40 columns):** met.
  - `test_a_kept_badge_in_the_middle_of_a_line_is_never_split` and `test_a_kept_badge_that_does_not_fit_moves_whole_to_the_next_line` in `tests/terminal/lines/test_line_wrapper.py`.
  - `test_a_badge_and_its_word_stay_on_one_line_at_40_columns` in `tests/terminal/progress/test_progress_tracker.py`, run in rich and in plain with step names 0 to 7 characters longer.
  - The tightened marker check in `tests/terminal/screens/test_screen_snapshots.py:222`.
  - Evidence: `docs/tickets/T0.09/tests-evidences/pytest.txt` (1323 passed).
- The other criteria were judged in round 1 and this diff does not change them. The checks still pass: `ruff-check.txt`, `ruff-format.txt`, `mypy.txt`, `pytest-harness.txt` (2504 passed).

### What to look at first
- `src/hscaffold/terminal/lines/line_wrapper.py:47-63`: the glue and restore around the greedy split. The glue character counts as one column, just like the space it stands for, so widths stay correct.
- `src/hscaffold/terminal/progress/progress_tracker.py:169` and `:220`: the badge passed as `keep`. The rich end lines in `progress-rich-40.txt` already kept `✅ done` together and did not change.
- This ticket touches no identity, permission, company data or secret.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- The README's wrapping step could mention kept text (K18).
- `Console.line` could pass `keep=badge` too, for robustness (K13).
- A `Notes:` bullet on the glue character in `LineWrapper`.
