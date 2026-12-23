I approve T3.26 for merge into `develop`: both blocking findings from the last review are fixed, and the fixes add no new blocking defect.

**Mode:** confirm fixes, round 1.

## 🔍 What changed since the last review
- **`rule pack off` on a Git pack:** it now removes only the project's copies of the rule (its page, its rule file, its enforcer files and its index entry) and records the rule as off in `rules.packs`. The pack's stored copy and its hash in `hscaffold.lock` stay as installed. Any install of that pin therefore gets the same bytes again, which meets REQ-T01-07 AC-4 and E-F3-04. A change made by hand to the stored copy is still reported as `pack-invalid`.
- **A new pack rule that starts as a `warning`:** it now always gets a backlog file, empty when no file breaks it. A file that breaks it later is reported as `rule-broken` by `hscaffold rule check`, as BR-F7-08 requires.

## ☑️ Acceptance criteria touched by the fixes
- **AC-4 (turning a rule off):**
  - `tests/module/rule/pack/removal/test_off.py::TestOff::test_the_pinned_hash_and_the_stored_copy_are_left_as_installed_and_the_check_finds_no_invalid_pack`
  - `tests/command/rule/test_pack.py`, whose assertion now covers only the project's pages folder
  - Result: pass.
- **AC-5 and AC-6 (adding and updating a pack, BR-F7-08):**
  - `tests/module/rule/pack/install/test_add.py::TestAdd::test_a_new_file_that_breaks_a_rule_added_to_clean_code_fails_the_check`
  - `tests/module/rule/pack/install/test_update.py::TestUpdate::test_a_new_rule_that_breaks_no_file_still_reports_a_later_new_break`
  - Result: pass.
- **Whole run:** `tests-evidences/pytest.txt` shows 20588 passed and 21 skipped. `mypy.txt` reports no issues, and `ruff-check.txt` is clean.

## 🔦 What to look at first
- `src/hscaffold/module/rule/pack/removal/removal.py`, `_off_git`: the files saved before the change are now only those `RulePackFiles.paths` lists. That list does not include the stored copy, so a failed `off` cannot touch the stored copy or the lock.
- `src/hscaffold/module/rule/pack/install/install.py`, `_located`: an in-scope rule whose starting severity is `error` still gets no backlog. That is correct, because an `error` rule already fails on every break.
- `src/hscaffold/module/rule/pack/file/file.py`, `remove`: it no longer deletes files under `<rules_dir>/packs/<name>/pages/`. The pack's `payload` never wrote those files.

The diff since the earlier tree also contains T5.22, telemetry and bootstrap-harness files. They came in when the ticket's tree was rebased onto `develop`. They are not this ticket's work and I did not review them here.

## 🧐 Assumptions accepted
None were reported in this round.

## 🔜 Follow-ups
- `src/hscaffold/module/rule/README.md`: the "Turning a rule off" paragraph could say that the stored copy and the lock are left as installed. Step 5, "Backlogs", could say that a `warning` rule that breaks no file gets an empty backlog.
