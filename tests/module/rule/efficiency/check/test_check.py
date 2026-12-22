from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.model.module.rule.efficiency.finding.finding import EfficiencyFinding
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from tests.module.rule.efficiency.check.helpers import (
    FixedFactsReader,
    console,
    line_of,
    printed,
    sample_facts,
    valid_report,
)


def finding(section: Optional[EfficiencySection], line: int, subject: str) -> EfficiencyFinding:
    return EfficiencyFinding(section=section, line=line, subject=subject, message="")


def found(text: str, tmp_path: Path) -> List[EfficiencyFinding]:
    return EfficiencyReportCheck(tmp_path).findings(text, sample_facts())


def shape(findings: List[EfficiencyFinding]) -> List[tuple]:
    return [(item.section, item.line, item.subject) for item in findings]


class TestEfficiencyReportCheck:
    def test_the_pinned_constants(self) -> None:
        assert EfficiencyReportCheck.LEVER_ID == r"^LV-P(\d+)-(\d{2})$"
        assert EfficiencyReportCheck.PLACEHOLDERS == ("TODO", "TBD", "FIXME", "{{", "}}")
        assert EfficiencyReportCheck.NOT_KNOWN == "not known"
        assert EfficiencyReportCheck.MERMAID == "```mermaid"

    def test_the_valid_report_gives_no_finding(self, tmp_path: Path) -> None:
        assert found(valid_report(), tmp_path) == []

    def test_a_missing_section_is_a_finding_at_line_zero(self, tmp_path: Path) -> None:
        text = valid_report().replace("## Rework\n", "")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.REWORK, 0, "Rework")]

    def test_an_out_of_order_section_is_a_finding_at_its_line(self, tmp_path: Path) -> None:
        text = (
            valid_report()
            .replace("## Time\n", "## @@\n")
            .replace("## Tokens\n", "## Time\n")
            .replace("## @@\n", "## Tokens\n")
        )
        assert shape(found(text, tmp_path)) == [(EfficiencySection.TIME, line_of(text, "## Time"), "Time")]

    def test_a_heading_with_an_icon_is_accepted(self, tmp_path: Path) -> None:
        text = valid_report().replace("## Gaps", "## 🕳️ Gaps")
        assert found(text, tmp_path) == []

    def test_a_report_without_a_status_callout_is_a_finding(self, tmp_path: Path) -> None:
        text = valid_report().replace("> Written from the facts of 2026-12-03 at 10:30\n", "")
        assert shape(found(text, tmp_path)) == [(None, 0, "status")]

    def test_a_report_without_a_mermaid_block_is_a_finding(self, tmp_path: Path) -> None:
        text = valid_report().replace("```mermaid", "```text")
        assert shape(found(text, tmp_path)) == [(None, 0, "mermaid")]

    def test_a_lever_with_an_id_of_another_phase_is_a_finding(self, tmp_path: Path) -> None:
        text = valid_report().replace("LV-P3-02", "LV-P2-01")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.LEVERS, line_of(text, "LV-P2-01"), "LV-P2-01")]

    def test_a_lever_without_a_priority_is_a_finding_naming_its_id(self, tmp_path: Path) -> None:
        text = valid_report().replace("| when-convenient |", "| soon |")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.LEVERS, line_of(text, "soon"), "LV-P3-02")]

    def test_a_levers_table_without_a_row_is_a_finding(self, tmp_path: Path) -> None:
        lines = [line for line in valid_report().split("\n") if not line.startswith("| LV-")]
        assert shape(found("\n".join(lines), tmp_path)) == [(EfficiencySection.LEVERS, 0, "levers")]

    def test_a_placeholder_is_a_finding_with_its_section_and_line(self, tmp_path: Path) -> None:
        text = valid_report().replace("Gaps: not known.", "Gaps: TODO.")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.GAPS, line_of(text, "TODO"), "TODO")]

    def test_a_figure_not_in_the_facts_is_named_as_written(self, tmp_path: Path) -> None:
        text = valid_report().replace("In all, 2000 tokens", "In all, 2000 tokens and 4,321 more")
        assert shape(found(text, tmp_path)) == [(EfficiencySection.TOKENS, line_of(text, "4,321"), "4,321")]

    def test_a_figure_in_the_mermaid_block_is_checked(self, tmp_path: Path) -> None:
        text = valid_report().replace('"haiku" : 200', '"haiku" : 999')
        assert shape(found(text, tmp_path)) == [(EfficiencySection.AT_A_GLANCE, line_of(text, "999"), "999")]

    def test_findings_are_sorted_by_line_and_subject(self, tmp_path: Path) -> None:
        text = (
            valid_report().replace("Gaps: not known.", "Gaps: 777 TODO.").replace("Rework: not known.", "Rework: 888.")
        )
        result = found(text, tmp_path)
        assert [item.line for item in result] == sorted(item.line for item in result)
        assert {item.subject for item in result} == {"777", "TODO", "888"}

    def test_the_same_text_checked_twice_gives_the_same_findings(self, tmp_path: Path) -> None:
        text = valid_report().replace("In all, 2000", "In all, 4,321")
        assert found(text, tmp_path) == found(text, tmp_path)

    def test_crlf_line_ends_give_the_same_findings(self, tmp_path: Path) -> None:
        text = valid_report().replace("In all, 2000", "In all, 4,321").replace("Gaps: not known.", "Gaps: TODO.")
        assert found(text.replace("\n", "\r\n"), tmp_path) == found(text, tmp_path)
        assert len(found(text, tmp_path)) == 2

    def test_figures_hold_the_pinned_values(self, tmp_path: Path) -> None:
        expected = {
            "4", "3",
            "10", "20", "5", "0", "35",
            "2", "1",
            "3600", "60", "1800", "30", "120", "5520", "92",
            "1000", "500", "200", "300", "700", "1500", "1700", "2000",
            "7200", "600",
        }  # fmt: skip
        assert EfficiencyReportCheck(tmp_path).figures(sample_facts()) >= expected
        assert EfficiencyReportCheck(tmp_path).figures(sample_facts()) == expected

    def test_a_valid_report_succeeds_and_prints_that_it_is_valid(self, tmp_path: Path) -> None:
        EfficiencyReportFile(tmp_path).write("P3", valid_report())
        out, stream = console()
        check = EfficiencyReportCheck(tmp_path, console=out, reader=FixedFactsReader(sample_facts()))
        assert asyncio.run(check.check("P3")) == ExitCode.SUCCESS
        assert printed(stream) == ["The efficiency report of P3 is valid."]

    def test_a_report_with_findings_fails_and_prints_each_with_its_section_and_line(self, tmp_path: Path) -> None:
        text = valid_report().replace("In all, 2000", "In all, 4,321")
        EfficiencyReportFile(tmp_path).write("P3", text)
        out, stream = console()
        check = EfficiencyReportCheck(tmp_path, console=out, reader=FixedFactsReader(sample_facts()))
        assert asyncio.run(check.check("P3")) == ExitCode.FAILURE
        lines = printed(stream)
        assert len(lines) == 1
        assert lines[0].startswith(f"Tokens line {line_of(text, '4,321')}: ")
        assert "4,321" in lines[0]

    def test_a_finding_outside_a_section_is_printed_as_the_report(self, tmp_path: Path) -> None:
        text = valid_report().replace("```mermaid", "```text")
        EfficiencyReportFile(tmp_path).write("P3", text)
        out, stream = console()
        check = EfficiencyReportCheck(tmp_path, console=out, reader=FixedFactsReader(sample_facts()))
        assert asyncio.run(check.check("P3")) == ExitCode.FAILURE
        assert printed(stream)[0].startswith("Report line 0: ")
