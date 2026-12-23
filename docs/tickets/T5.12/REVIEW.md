## 🔍 Review of T5.12 (round 2, confirming the fixes)

**Verdict:** 🟢 Approved. Both blocking findings from round 1 are fixed, and the fix diff adds no blocking defect.

### What changed since round 1
- **A failing analyst answer no longer touches the report.** `EfficiencyReportWriting.write` checks the answer before writing anything and only writes when the check finds no problems. A report that is already valid survives a bad second phase end, and the start rule no longer goes back to holding the next phase.
- **"Done" now uses the configured development branch.** When no `DoneTickets` is passed in, `PhaseFactsReader` reads `git.development-branch` from `harness.yaml` at each read. The facts, the check, the writing and `PhaseEnd` now agree with `StartRule` and `TicketGroup`. The hard-coded `develop` is gone.

### Previous blocking findings
| Finding | Evidence | Result |
| --- | --- | --- |
| The report is overwritten and then removed when the check fails | `test_a_failing_answer_leaves_a_valid_report_already_written_unchanged` (tests/module/rule/efficiency/writing/test_writing.py) | ✅ Resolved |
| The fact reader hard-codes `develop` | `test_a_ticket_merged_on_the_configured_development_branch_reads_as_done` and `test_a_reader_without_a_usable_harness_file_is_refused` (tests/module/rule/efficiency/fact/test_fact.py) | ✅ Resolved |

Gate evidence (`docs/tickets/T5.12/tests-evidences/verdict.json`, `pytest.txt`): ruff, format, mypy and the full pytest run all pass, 29345 passed and 38 skipped.

### Look at first
- `src/hscaffold/module/rule/efficiency/writing/writing.py`, in `write`: the order is check, then write, with no `remove` left.
- `src/hscaffold/module/rule/efficiency/fact/fact.py`, in `_done`: it loads `harness.yaml`, logs only `type(error).__name__` (no secret or value) and raises `SERuleConfigRefusedError`. The file is read on every `read()` call.

### Assumptions accepted
None new in this round.

### Follow-ups
- `PhaseFactsReader._done` duplicates `RulesFlow.harness()`. When `PhaseEnd` hits an unusable `harness.yaml`, it now reports a rules-module error. Callers could pass the branch in instead.
- In the test file, move `HARNESS_ON_MAIN` to `helpers.py` and rename it, since the branch it sets is `trunk`.
- `EfficiencyReportFile.remove` no longer has a caller in `src/`.
