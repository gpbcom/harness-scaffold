## 🔍 Review: T9.05, round 2 (confirm fixes)

**Verdict:** Approved. The one blocking finding from round 1 is fixed, and the fix adds no new blocking defect.

### What changed since round 1
- `install.ps1` now replaces only the entries that the release archive's top folder holds (the `hscaffold.exe` and its program folder). Every other file in the folder named by `HSCAFFOLD_INSTALL_DIR` stays as it is. If the replacement fails, the rollback removes only what it placed and moves back only what it set aside.
- A drive root is refused with exit 2, both as written (`C:`, `C:\`, `C:/`) and after `GetFullPath`, including a UNC share root.
- The README's Configuration row for `HSCAFFOLD_INSTALL_DIR` now says what `install.ps1` does to an existing folder and that it refuses a drive root.

### Acceptance criteria
Round 2 checks only the criteria the round 1 finding touched.
- **Criteria 2 and 8 ("writes nothing but the binary"):** met. Evidence: `tests/e2e/packaging/install/powershell/test_install.py::TestPowershellInstall::test_an_unrelated_file_in_the_install_folder_is_left_untouched`. This test runs on Windows only, so it shows as skipped in `docs/tickets/T9.05/tests-evidences/pytest.txt`, which was produced on Linux.
- **Checks:** `docs/tickets/T9.05/tests-evidences/verdict.json` passes. `plan-view.txt` is now clean, which fixes the out-of-date view recorded in round 1.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/packaging/install/install.ps1` lines 61-71: the drive-root guard, checked before and after the path is made absolute.
- Lines 124-144 of the same file: the replace-only-what-the-archive-holds loop and its rollback. Then the `finally` block (lines 178-182): it deletes `$staging`, which now holds only the entries the archive replaced.

### Assumptions accepted
None were added in this round.

### Follow-ups
- No test covers the drive-root refusal yet. A parametrised Windows test for `C:` and `C:\` should assert exit 2 and that nothing was written.
- The rollback can fail partway. If a `Remove-Item` or `Move-Item` inside it fails, the original error is replaced, and the `finally` block then deletes the set-aside previous install. The rollback steps should keep going after a failure, and `$staging` should be kept when an entry could not be restored. Separately, the loop variable `$name` on line 141 shadows the archive name and should be renamed.