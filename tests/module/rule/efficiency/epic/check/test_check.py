from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.model.module.rule.efficiency.finding.finding import EfficiencyFinding
from hscaffold.module.rule.efficiency.epic.check.check import EpicReportCheck
from hscaffold.module.rule.efficiency.exception import SEEfficiencyReportMissingError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from tests.module.rule.efficiency.check.helpers import console, line_of, printed
from tests.module.rule.efficiency.epic.check.helpers import (
    FixedEpicFactsReader,
    previous_report,
    sample_epic_facts,
    valid_epic_report,
)


def found(text: str, tmp_path: Path, previous: Optional[str] = None) -> List[EfficiencyFinding]:
    return EpicReportCheck(tmp_path).findings(text, sample_epic_facts(), previous)


def shape(findings: List[EfficiencyFinding]) -> List[tuple]:
    return [(item.section, item.line, item.subject) for item in findings]


def run(
    text: str, tmp_path: Path, previous: Optional[str] = None, previous_text: Optional[str] = None
) -> Tuple[ExitCode, List[str]]:
    files = EfficiencyReportFile(tmp_path)
    files.write("E3.1", text)
    if previous_text is not None and previous is not None:
        files.write(previous, previous_text)
    out, stream = console()
    reader = FixedEpicFactsReader(sample_epic_facts(), previous)
    check = EpicReportCheck(tmp_path, console=out, reader=reader)
    return asyncio.run(check.check("E3.1")), printed(stream)


class TestEpicReportCheck:
    def test_the_pinned_constants(self) -> None:
        assert EpicReportCheck.LEVER_ID == r"^LV-E(\d+\.\d+)-(\d{2})$"
        assert EpicReportCheck.LEVER.pattern == EpicReportCheck.LEVER_ID
        assert EpicReportCheck.CITED.pattern == r"\bLV-E\d+\.\d+-\d{2}\b"

    def test_the_valid_report_gives_no_finding(self, tmp_path: Path) -> None:
        assert found(valid_epic_report(), tmp_path) == []

    def test_a_valid_report_succeeds_and_prints_that_it_is_valid(self, tmp_path: Path) -> None:
        code, lines = run(valid_epic_report(), tmp_path)
        assert code == ExitCode.SUCCESS
        assert lines == ["The efficiency report of E3.1 is valid."]

    def test_a_figure_not_in_the_facts_is_a_finding_with_its_section_and_line(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("In all, 2000 tokens", "In all, 2000 tokens and 4,321 more")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.TOKENS, line_of(text, "4,321"), "4,321")]

    def test_a_report_with_a_wrong_figure_fails_and_prints_its_heading_and_line(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("In all, 2000", "In all, 4,321")
        code, lines = run(text, tmp_path)
        assert code == ExitCode.FAILURE
        assert len(lines) == 1
        assert lines[0].startswith(f"Tokens line {line_of(text, '4,321')}: ")
        assert "4,321" in lines[0]

    def test_a_finding_outside_a_section_is_printed_as_the_report(self, tmp_path: Path) -> None:
        code, lines = run(valid_epic_report().replace("```mermaid", "```text"), tmp_path)
        assert code == ExitCode.FAILURE
        assert lines[0].startswith("Report line 0: ")

    def test_a_lever_without_a_priority_is_a_finding_naming_its_id(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("| before-next-phase |", "| soon |")
        result = found(text, tmp_path)
        assert shape(result) == [(EfficiencySection.LEVERS, line_of(text, "soon"), "LV-E3.1-01")]
        assert result[0].message == "The lever LV-E3.1-01 has no priority."

    @pytest.mark.parametrize("other", ["LV-E3.2-01", "LV-P3-01"])
    def test_a_lever_id_of_another_epic_or_of_a_phase_is_a_finding(self, tmp_path: Path, other: str) -> None:
        text = valid_epic_report().replace("LV-E3.1-02", other)
        result = found(text, tmp_path)
        assert shape(result) == [(EfficiencySection.LEVERS, line_of(text, other), other)]
        assert result[0].message == f"The lever ID {other} is not of E3.1."

    def test_the_lever_ids_in_the_text_are_never_read_as_figures(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("Rework: not known.", "Rework: not known, see LV-E3.1-01 and LV-E3.1-02.")
        assert found(text, tmp_path) == []

    def test_a_lever_of_the_previous_epic_not_cited_is_not_followed_up(self, tmp_path: Path) -> None:
        previous = previous_report("LV-E2.1-01", "LV-E2.1-02")
        result = found(valid_epic_report(), tmp_path, previous)
        assert shape(result) == [
            (EfficiencySection.LEVERS, 0, "LV-E2.1-01"),
            (EfficiencySection.LEVERS, 0, "LV-E2.1-02"),
        ]
        assert result[0].message == "The lever LV-E2.1-01 of the previous epic is not followed up."

    def test_citing_a_lever_of_the_previous_epic_anywhere_removes_its_finding(self, tmp_path: Path) -> None:
        previous = previous_report("LV-E2.1-01", "LV-E2.1-02")
        text = valid_epic_report().replace("Rework: not known.", "Rework: not known, LV-E2.1-01 was done.")
        assert shape(found(text, tmp_path, previous)) == [(EfficiencySection.LEVERS, 0, "LV-E2.1-02")]

    def test_no_previous_report_means_no_follow_up_finding(self, tmp_path: Path) -> None:
        assert found(valid_epic_report(), tmp_path, None) == []

    def test_the_findings_are_sorted_by_line_and_subject(self, tmp_path: Path) -> None:
        text = (
            valid_epic_report()
            .replace("Gaps: not known.", "Gaps: 777 TODO.")
            .replace("Rework: not known.", "Rework: 888.")
        )
        result = found(text, tmp_path, previous_report("LV-E2.1-01"))
        assert [(item.line, item.subject) for item in result] == sorted((item.line, item.subject) for item in result)
        assert {item.subject for item in result} == {"777", "TODO", "888", "LV-E2.1-01"}

    def test_lever_ids_lists_the_ids_of_the_lever_rows_in_order_once_each(self, tmp_path: Path) -> None:
        text = valid_epic_report() + "\n| LV-E3.1-01 | again | 1 min | S | x | during-phase |\nLV-E3.1-09 in prose\n"
        assert EpicReportCheck(tmp_path).lever_ids(text) == ["LV-E3.1-01", "LV-E3.1-02"]

    def test_lever_ids_of_a_text_without_a_lever_row_is_empty(self, tmp_path: Path) -> None:
        assert EpicReportCheck(tmp_path).lever_ids("# Title\n\nNothing here.\n") == []

    def test_check_reads_the_previous_report_when_it_exists(self, tmp_path: Path) -> None:
        code, lines = run(valid_epic_report(), tmp_path, "E2.1", previous_report("LV-E2.1-01"))
        assert code == ExitCode.FAILURE
        assert lines == ["Levers line 0: The lever LV-E2.1-01 of the previous epic is not followed up."]

    def test_check_ignores_a_previous_epic_whose_report_does_not_exist(self, tmp_path: Path) -> None:
        code, lines = run(valid_epic_report(), tmp_path, "E2.1")
        assert code == ExitCode.SUCCESS
        assert lines == ["The efficiency report of E3.1 is valid."]

    def test_a_missing_report_raises_the_missing_error(self, tmp_path: Path) -> None:
        out, _ = console()
        check = EpicReportCheck(tmp_path, console=out, reader=FixedEpicFactsReader(sample_epic_facts()))
        with pytest.raises(SEEfficiencyReportMissingError):
            asyncio.run(check.check("E3.1"))

    def test_the_same_text_checked_twice_gives_the_same_findings(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("In all, 2000", "In all, 4,321")
        previous = previous_report("LV-E2.1-01")
        assert found(text, tmp_path, previous) == found(text, tmp_path, previous)

    def test_crlf_line_ends_give_the_same_findings(self, tmp_path: Path) -> None:
        text = valid_epic_report().replace("In all, 2000", "In all, 4,321").replace("Gaps: not known.", "Gaps: TODO.")
        previous = previous_report("LV-E2.1-01")
        assert found(text.replace("\n", "\r\n"), tmp_path, previous) == found(text, tmp_path, previous)
        assert len(found(text, tmp_path, previous)) == 3
