from __future__ import annotations

import io
from typing import Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.drift.report import DriftReportPrinter
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.report import DriftReport


def _show(plain_console: Tuple[TerminalConsole, io.StringIO], report: DriftReport) -> str:
    console, stream = plain_console
    DriftReportPrinter(console=console).display(report)
    return stream.getvalue()


class TestDriftReportPrinter:
    def test_a_clean_report_prints_only_no_drift(self, plain_console: Tuple[TerminalConsole, io.StringIO]) -> None:
        assert _show(plain_console, DriftReport()) == "No drift.\n"

    def test_a_drifted_finding_is_listed_with_its_fix_after_it(
        self, plain_console: Tuple[TerminalConsole, io.StringIO]
    ) -> None:
        report = DriftReport(findings=[DriftFinding(path="a.md", state=DriftState.DRIFTED)])
        output = _show(plain_console, report)
        lines = output.splitlines()
        index = next(i for i, line in enumerate(lines) if "a.md" in line)
        assert "edited by hand" in lines[index]
        assert DriftReportPrinter.FIXES[DriftState.DRIFTED] in "\n".join(lines[index + 1 :])
        assert "No drift." not in output

    def test_a_missing_finding_is_listed_with_its_fix(self, plain_console: Tuple[TerminalConsole, io.StringIO]) -> None:
        report = DriftReport(findings=[DriftFinding(path="b.md", state=DriftState.MISSING)])
        lines = _show(plain_console, report).splitlines()
        index = next(i for i, line in enumerate(lines) if "b.md" in line)
        assert "missing" in lines[index]
        assert "Run hscaffold upgrade." in "\n".join(lines[index + 1 :])

    def test_an_unreadable_finding_shows_its_detail(self, plain_console: Tuple[TerminalConsole, io.StringIO]) -> None:
        report = DriftReport(
            findings=[DriftFinding(path="c.md", state=DriftState.UNREADABLE, detail="Permission denied")]
        )
        lines = _show(plain_console, report).splitlines()
        line = next(line for line in lines if "c.md" in line)
        assert "unreadable" in line
        assert "(Permission denied)" in line

    def test_several_findings_are_printed_in_order_each_with_its_fix(
        self, plain_console: Tuple[TerminalConsole, io.StringIO]
    ) -> None:
        report = DriftReport(
            findings=[
                DriftFinding(path="z.md", state=DriftState.MISSING),
                DriftFinding(path="a.md", state=DriftState.DRIFTED),
            ]
        )
        output = _show(plain_console, report)
        drifted_fix = DriftReportPrinter.FIXES[DriftState.DRIFTED]
        missing_fix = DriftReportPrinter.FIXES[DriftState.MISSING]
        assert "No drift." not in output
        assert output.index("a.md") < output.index(drifted_fix) < output.index("z.md") < output.index(missing_fix)

    @pytest.mark.parametrize("state", list(DriftState))
    def test_the_plain_output_holds_no_escape_character(
        self, plain_console: Tuple[TerminalConsole, io.StringIO], state: DriftState
    ) -> None:
        report = DriftReport(findings=[DriftFinding(path="d.md", state=state)])
        assert "\x1b" not in _show(plain_console, report)

    def test_reasons_and_fixes_have_one_entry_per_state(self) -> None:
        assert set(DriftReportPrinter.REASONS) == set(DriftState)
        assert set(DriftReportPrinter.FIXES) == set(DriftState)
