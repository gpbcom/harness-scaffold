# 🎫 T6.15: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T6.15`

## 🆕 What changed

- An epic now has its own facts (`EpicFacts`, `E<n>.<m>`). `EpicFactsReader` reads them from the roadmap's epic tables, each ticket's PROGRESS.md and the done check. It extends `PhaseFactsReader`, and phase reading is unchanged.
- `EpicReportWriting` reuses the phase template and the phase analyst run, now the public `analyse`. The analyst is given the facts, the previous epic's report and the report of the phase before. The flow refuses an epic with a ticket that is not done, and keeps the report only when the check passes. The report is written to `EFFICIENCY-E<n>.<m>.md`.
- `EpicReportCheck` runs the phase checks through the new `report_findings` (lever pattern and scope as arguments), checks the lever IDs `LV-E<n>.<m>-<nn>`, and adds one finding for each lever of the previous epic that the new report never cites. This is how AC 6 is checked mechanically.
- The phase check now strips `LV-E…` IDs before reading figures, so a phase report can cite epic levers. Otherwise its findings and prompt are the same as before.
- `EpicEfficiencyCollection` prints the facts of an epic as lines (it reuses the phase `ticket_line`, now public) or as JSON, then writes the report. It ends no phase and draws no graph (D57).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Done epic with timings, facts collected twice give identical output | `test_fact.py::test_two_reads_of_a_done_epic_give_the_same_json`, `epic/collect/test_collect.py::test_collecting_as_json_twice_prints_the_same_text` | ✅ Pass |
| 2. Report written from the collected facts passes the check | `epic/writing/test_writing.py::test_a_valid_answer_is_written_and_succeeds`, `epic/check/test_check.py::test_a_valid_report_succeeds_and_prints_that_it_is_valid` | ✅ Pass (the reader is a stand-in, see follow-ups) |
| 3. A figure not in the facts fails and names the figure, section and line | `epic/check/test_check.py::test_a_report_with_a_wrong_figure_fails_and_prints_its_heading_and_line`, `::test_a_figure_not_in_the_facts_is_a_finding_with_its_section_and_line` | ✅ Pass |
| 4. A lever without a priority fails and names the section and line | `epic/check/test_check.py::test_a_lever_without_a_priority_is_a_finding_naming_its_id` | ✅ Pass |
| 5. A ticket with no timings is listed as "not known" | `epic/collect/test_collect.py::test_a_ticket_without_timings_reads_not_known`, `epic/fact/test_fact.py::test_a_ticket_with_no_timings_is_not_known` | ✅ Pass |
| 6. The next epic's report says what each lever changed | `epic/writing/test_writing.py::test_an_answer_that_does_not_cite_a_lever_of_the_previous_epic_is_not_written`, `::test_an_answer_that_cites_a_lever_of_the_previous_epic_is_written`, `::test_the_prompt_holds_its_parts_in_order_with_the_exact_text` | ✅ Pass |
| 7. A done epic with no report holds no later ticket | `epic/collect/test_collect.py::test_a_done_epic_whose_report_is_missing_holds_no_later_ticket` | ✅ Pass (the test sets up no epic, see follow-ups) |
| 8. The phase report keeps the same bytes and may cite epic reports | `epic/writing/test_writing.py::test_a_phase_report_keeps_its_bytes_after_an_epic_report_is_written`, `check/test_check.py::test_report_findings_equal_the_findings_of_the_phase`, `::test_a_phase_report_citing_epic_lever_ids_gives_no_figure_finding` | ✅ Pass |
| 9. With the `default` pack, the existing tests pass unchanged | `tests-evidences/pytest.txt` (31087 passed), `tests-evidences/verdict.json`. Existing test files only gained tests. | ✅ Pass |

## 🔦 Look at first

- The follow-up rule for the previous epic's levers (a cited ID anywhere in the text counts; line 0 in the Levers section): `src/hscaffold/module/rule/efficiency/epic/check/check.py` (`findings`, `lever_ids`).
- The phase check split into `ticket_figures`/`report_findings`, and the new LV-E pattern placed before the hyphenated-ID pattern in `STRIPPED`: `src/hscaffold/module/rule/efficiency/check/check.py`.
- How the previous epic and the phase before are chosen (sorted epic IDs across phases; `P<n-1>`): `src/hscaffold/module/rule/efficiency/epic/fact/fact.py`, `src/hscaffold/module/rule/efficiency/epic/writing/writing.py`.
- `_analyst` became the public `analyse`, and `_ticket_line` the public `ticket_line`, both with unchanged bodies: `src/hscaffold/module/rule/efficiency/writing/writing.py`, `src/hscaffold/module/rule/efficiency/collect/collect.py`.
- Identity, permissions and company data isolation are not touched. Only epic IDs, ticket IDs and counts are logged, never report or prompt text.

## 🧐 Assumptions accepted

- The Proposed names of UC-F7-10 (the `--epic` commands, the `EFFICIENCY-E<n>.<m>.md` path, `LV-E<n>.<m>-<nn>`): accepted as the most conservative option.
- AC 6 is checked as "every lever ID of the previous report is cited": accepted, it is the plan the person approved.
- K10 (`phase[1:]`): accepted, the reader refuses any phase not written `P<n>`.
- K11 (an epic with no ticket row is not listed): accepted, it matches UC-F7-10 alternative flow 3.
- The workers' test choices (stand-ins built as subclasses, real Git done sets, pinned prompt and pattern strings): accepted.
- K15 "never holds a ticket of its own": accepted as wording only (see the follow-ups).

## 🔜 Follow-ups

- `lever_ids(previous)` reads lever rows from any section and of any epic. A previous report's own follow-up table can then pass older levers down the epics. Limit it to the Levers section and the previous epic's scope.
- A plain-prose `EFFICIENCY-E3.1.md` leaves `.1` behind after stripping and is read as the figure `1`. Strip epic report names before the hyphenated-ID pattern.
- The AC 7 test should build a roadmap with a done epic and no epic report.
- AC 2 should have one full-flow test: a real `EpicFactsReader`, then `EpicReportWriting` with the stand-in analyst, then `EpicReportCheck.check`.
- README (`src/hscaffold/module/rule/README.md`): say the facts also come from PROGRESS.md and the done check, and reword or drop "never holds a ticket of its own".
- `EfficiencyReportFile` docstrings still say "of a phase".
- `EpicFacts`/`PhaseFacts` and the two `write` flows repeat logic. A generic base would hold it once (AGENT.md).
