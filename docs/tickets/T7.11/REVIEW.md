## 🔍 Review: T7.11, round 2 (confirm fixes)

**Verdict:** Approve. Both blocking findings from round 1 are fixed. The fix diff brings in no new blocking defect.

### What changed in this round
- With no terminal, the import no longer names a command that cannot run (`adopt --from --yes`). It prints its own line, `Run hscaffold adopt --from <source> in a terminal to write the changes.`, logs at WARNING, writes nothing and exits 1. A declined answer still goes through `WriteApproval.settle`.
- The command and adoption READMEs no longer claim a `--yes` option. They now describe what happens with no terminal. The adoption README header sentence now starts with a capital.
- The checks evidence was re-run onto origin/develop a06a9ddbc163. mypy now passes (the two test typing errors are fixed), and pytest reports 28779 passed and 34 skipped (`docs/tickets/T7.11/tests-evidences/verdict.json`, `passed: true`).

### Acceptance criteria
This round only checks the fixes. The criteria of round 1 still stand. The criterion this round touches is the unattended path of UC-F2-08 A4. Its evidence is `tests/module/adoption/importer/importer/test_rerun.py::TestRerun::test_with_no_terminal_and_no_yes_the_preview_is_printed_nothing_is_written_and_it_fails`, which passes (`tests-evidences/pytest.txt`).

### What to look at first
- `src/hscaffold/module/adoption/importer/importer.py`, lines 171-177: the new UNATTENDED branch comes before `settle`. It runs before any page is created or the import map is written, so nothing is written to the project's files.
- In the replace loop (around line 196), `settle` is still called. It can no longer get UNATTENDED there, because the first question would already have returned it.

### Assumptions accepted
- `adopt` keeps no `--yes` option, as in the approved plan. Without a terminal, nothing is written and the person is sent to a terminal. This is the conservative reading of UC-F2-08 A4 and BR-F2-01.

### Follow-ups
- `importer.py`: the docstrings of `COMMAND` and `assume_yes` still describe a declined command line and a `--yes` flag.
- `module/adoption/README.md`: one line of the "Preview and confirmation" bullet is over 120 characters.
