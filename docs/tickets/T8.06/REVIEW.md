# 🎫 T8.06: Review note

**Verdict:** ✅ Approved (confirm fixes, round 1 continued) · **Branch:** `feature/tickets`

## 🆕 What changed

- `QaReportRun` reads `verdicts.json`. It files the findings through the project-management adapter (`ToolBugSink`), or through the file sink when there is no tool or on a dry run. It then writes `REPORT.md` in the plain form of S-F8-01.
- `BugFiling` merges the findings into one report per fingerprint and follows each against the ledger. Findings with no specification are refused as unclassified. New findings are ranked by severity, then impact, and filed up to the cap (50). The rest are held.
- Every tool call, the read of an earlier item included, is retried with a growing delay. When the tool stays unreachable, the filing stops as resumable: nothing more is sent, known items are recorded as seen again, and `REPORT.md` and the ledger are still written.
- REOPENED and SEEN_AGAIN are recorded in the ledger and the report only. The tool's item is not reopened and gets no comment, because the interface has no operation for either (an assumption recorded in PROGRESS.md).
- Secrets are redacted from the title, the body and the text evidence. The tool sink never sends attachments.

## ☑️ Acceptance criteria

All checks pass: `tests-evidences/verdict.json` (passed) and `tests-evidences/pytest.txt` (32,528 passed).

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Two runs on the same inputs file each item once | `test_repeat.py::test_two_runs_on_the_same_inputs_file_each_fingerprint_once` | ✅ Pass |
| 2. A planted token is absent from the filed text and the uploads | `test_secret.py::test_a_token_in_a_log_never_reaches_the_tool` | ✅ Pass |
| 3. Cap 2 and 5 failures: 2 filed, cap reached | `test_cap.py::test_the_cap_files_the_most_severe_and_holds_the_rest`, `test_state.py::test_a_run_that_reached_the_cap_says_how_many_items_were_filed` | ✅ Pass |
| 4. No adapter: the file sink, and the report says so | `test_run.py::test_with_no_adapter_the_items_are_in_the_file_sink` | ✅ Pass |
| 5. A bug with no citation is refused and unclassified | `test_item.py::test_a_bug_without_a_specification_is_refused_and_never_filed` | ✅ Pass |
| 6. A won't-fix item is not reopened and is listed | `test_repeat.py::test_a_report_the_team_declined_is_never_reopened` | ✅ Pass |
| 7. Each filed item names its replay command | `test_item.py::test_a_filed_item_carries_its_replay_command_and_fingerprint_label` | ✅ Pass |
| 8. A write outside the adapter or the file sink is refused | `test_route.py::test_a_sink_of_another_kind_is_refused_before_anything_happens` | ✅ Pass |
| 9. The report shows counts, coverage, findings, items with replay, and cost | `test_run.py::test_the_text_holds_every_section_of_the_report`, `test_done.py::test_the_done_report_has_these_lines_in_this_order` | ✅ Pass |

## 🔦 Look at first

- **The interruption path.** In `src/hscaffold/module/qa/bug/filing/filing.py`, look at `_triage` (the `try` around `_known`, then the second call with `reachable=False`) and at `_file_new(new, interrupted)`. The tests that cover it are `tests/module/qa/bug/filing/test_route.py::test_a_tool_that_cannot_read_a_known_item_interrupts_the_filing_and_files_nothing` and `::test_the_report_is_still_written_when_a_known_item_cannot_be_read`.
- **The shared retry.** `ToolBugSink._retried` in `src/hscaffold/module/qa/bug/sink/tool/tool.py` now serves both `file()` and `closed()`. An unauthorised credential is still raised at once, never retried.
- **Secrets path (no company data in this ticket).** Read these line by line: `src/hscaffold/module/qa/bug/redaction/redaction.py`, `BugFiling._send`, and `FileBugSink.file` in `sink/file/file.py`. The JSON copy that `FileBugSink.file` writes is still unredacted (a follow-up from round 1).
- **The harness gate is untouched.** The `FailureClassifier` change of round 1 is reverted, so the ticket no longer changes TKT-13.

## 🧐 Assumptions accepted

- **No reopen and no comment through the adapter.** Accepted: the interface has neither operation, and TICKET.md asks for such gaps to be recorded. This one is in PROGRESS.md, the README and the `FilingStatus` docstrings.
- **Won't fix and duplicate are read from the ledger only.** Accepted: this is the conservative reading, and it is recorded.
- **After one read fails every attempt, the tool is not asked again in the run.** Accepted: UC-F8-05 asks for a resumable stop that still writes the report.

## 🔜 Follow-ups

- After an interruption, a known item the tool would report closed is shown as seen again. Its ledger state is not changed, so the next run reads it again. Note this in `_triage`, or test it.
- Replace the round-1 text in `docs/tickets/T8.06/REVIEW.md` with this note.
- From round 1:
  - redact the file sink's JSON copy;
  - name the sink in the cap-reached line;
  - add an end-to-end `QaReportRun` test with a cap of 2;
  - `BugFingerprint` has no caller in `src/` yet;
  - a REOPENED ledger entry is reported as reopened on every run.
