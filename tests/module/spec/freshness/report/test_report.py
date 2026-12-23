from __future__ import annotations

import io
import json
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.freshness.enums import (
    FreshnessCheck,
    FreshnessProblem,
    FreshnessReportFormat,
    FreshnessStatus,
)
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.module.spec.freshness.report.report import FreshnessReport


class TestFreshnessReport:
    def _report(self, monkeypatch: pytest.MonkeyPatch, terminal: bool) -> Tuple[FreshnessReport, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: terminal)
        monkeypatch.setattr(keys, "isatty", lambda: terminal)
        environment = {"COLUMNS": "200", "TERM": "xterm-256color"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
        return FreshnessReport(TerminalConsole(probe)), out

    def _finding(
        self,
        status: FreshnessStatus = FreshnessStatus.FAIL,
        check: FreshnessCheck = FreshnessCheck.MOCKUP,
        problem: FreshnessProblem = FreshnessProblem.MISSING,
        screen: Optional[str] = "S-F6-01",
        state: Optional[str] = "empty",
        device: Optional[str] = None,
        theme: Optional[str] = None,
        hint: Optional[str] = None,
        message: str = "No mock-up.",
    ) -> FreshnessFinding:
        return FreshnessFinding(
            status=status,
            check=check,
            problem=problem,
            message=message,
            screen=screen,
            state=state,
            device=device,
            theme=theme,
            hint=hint,
        )

    def _note(self, screen: str = "S-F2-03") -> FreshnessFinding:
        return self._finding(
            status=FreshnessStatus.NOTE,
            check=FreshnessCheck.SCREENSHOT,
            problem=FreshnessProblem.NOT_CAPTURED,
            screen=screen,
            state="normal",
            message="Native toolkit.",
        )

    def _gaps(self) -> List[FreshnessFinding]:
        return [
            self._finding(screen="S-F6-01", state="empty"),
            self._finding(screen="S-F6-01", state="error"),
            self._finding(screen="S-F6-02", state="normal", problem=FreshnessProblem.STALE),
            self._note(),
        ]

    def test_the_console_is_kept(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, _ = self._report(monkeypatch, terminal=False)
        assert isinstance(report.console, TerminalConsole)

    @pytest.mark.parametrize(
        ("device", "theme", "hint", "expected"),
        [
            (None, None, None, "FAIL  S-F6-01  state empty  mock-up  missing  No mock-up."),
            ("desktop", None, None, "FAIL  S-F6-01  state empty  mock-up  missing  desktop  No mock-up."),
            ("desktop", "dark", None, "FAIL  S-F6-01  state empty  mock-up  missing  desktop dark  No mock-up."),
            (None, "dark", None, "FAIL  S-F6-01  state empty  mock-up  missing  No mock-up."),
            (
                None,
                None,
                "hscaffold spec gui mockups --screen S-F6-01",
                "FAIL  S-F6-01  state empty  mock-up  missing  No mock-up.  "
                "run: hscaffold spec gui mockups --screen S-F6-01",
            ),
            (
                "mobile",
                "light",
                "hscaffold spec gui screenshots",
                "FAIL  S-F6-01  state empty  mock-up  missing  mobile light  No mock-up.  "
                "run: hscaffold spec gui screenshots",
            ),
        ],
    )
    def test_a_line_joins_its_parts_with_two_spaces(
        self,
        monkeypatch: pytest.MonkeyPatch,
        device: Optional[str],
        theme: Optional[str],
        hint: Optional[str],
        expected: str,
    ) -> None:
        report, _ = self._report(monkeypatch, terminal=False)
        assert report.line(self._finding(device=device, theme=theme, hint=hint)) == expected

    def test_a_line_without_screen_or_state_shows_a_dash(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, _ = self._report(monkeypatch, terminal=False)
        finding = self._finding(
            status=FreshnessStatus.NOTE,
            check=FreshnessCheck.MANIFEST,
            problem=FreshnessProblem.ORPHANED,
            screen=None,
            state=None,
            message="An entry with no screen.",
        )
        assert report.line(finding) == "NOTE  -  state -  manifest  orphaned  An entry with no screen."

    def test_findings_are_ordered_failures_first_then_by_screen_and_state(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, _ = self._report(monkeypatch, terminal=False)
        note = self._note(screen="S-F1-01")
        last = self._finding(screen="S-F6-02", state="empty")
        second = self._finding(screen="S-F6-01", state="error")
        first = self._finding(screen="S-F6-01", state="empty")
        assert report.ordered([note, last, second, first]) == [first, second, last, note]

    def test_findings_of_one_state_are_ordered_by_check_device_and_theme(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, _ = self._report(monkeypatch, terminal=False)
        page = self._finding(check=FreshnessCheck.PAGE)
        manifest = self._finding(check=FreshnessCheck.MANIFEST)
        mockup = self._finding(check=FreshnessCheck.MOCKUP)
        dark = self._finding(check=FreshnessCheck.SCREENSHOT, device="desktop", theme="dark")
        light = self._finding(check=FreshnessCheck.SCREENSHOT, device="desktop", theme="light")
        mobile = self._finding(check=FreshnessCheck.SCREENSHOT, device="mobile", theme="dark")
        shuffled = [mobile, light, mockup, dark, page, manifest]
        assert report.ordered(shuffled) == [page, manifest, mockup, dark, light, mobile]

    def test_plain_text_without_findings_prints_nothing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, terminal=False)
        report.write_findings([], FreshnessReportFormat.TEXT, 9, 41)
        assert out.getvalue() == ""

    def test_plain_text_prints_only_the_lines_of_the_findings_in_the_given_order(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, terminal=False)
        findings = [self._note(), self._finding()]
        report.write_findings(findings, FreshnessReportFormat.TEXT, 9, 41)
        assert out.getvalue() == "".join(f"{report.line(finding)}\n" for finding in findings)

    def test_terminal_text_with_failures_prints_the_header_and_the_failed_result(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, terminal=True)
        findings = self._gaps()
        report.write_findings(findings, FreshnessReportFormat.TEXT, 9, 41)
        assert out.getvalue().splitlines() == [
            "Checking 9 screens, 41 states",
            *[report.line(finding) for finding in findings],
            "Result  FAIL: 3 gaps in 2 screens. Exit code 1.",
        ]

    @pytest.mark.parametrize("notes", [0, 2])
    def test_terminal_text_with_at_most_notes_prints_an_ok_result(
        self, monkeypatch: pytest.MonkeyPatch, notes: int
    ) -> None:
        report, out = self._report(monkeypatch, terminal=True)
        findings = [self._note() for _ in range(notes)]
        report.write_findings(findings, FreshnessReportFormat.TEXT, 9, 41)
        assert out.getvalue().splitlines() == [
            "Checking 9 screens, 41 states",
            *[report.line(finding) for finding in findings],
            "ok  41 states, all complete and fresh",
            "Result  ok",
        ]

    @pytest.mark.parametrize("terminal", [False, True])
    def test_json_is_one_object_of_the_findings_and_their_counts(
        self, monkeypatch: pytest.MonkeyPatch, terminal: bool
    ) -> None:
        report, out = self._report(monkeypatch, terminal=terminal)
        findings = [self._finding(device="desktop", theme="dark"), *self._gaps()[1:]]
        report.write_findings(findings, FreshnessReportFormat.JSON, 9, 41)
        expected = {
            "findings": [finding.model_dump(mode="json") for finding in findings],
            "failures": 3,
            "notes": 1,
            "off": False,
        }
        assert out.getvalue() == json.dumps(expected, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
        first = json.loads(out.getvalue())["findings"][0]
        assert {key: first[key] for key in ("screen", "state", "device", "theme", "check", "message")} == {
            "screen": "S-F6-01",
            "state": "empty",
            "device": "desktop",
            "theme": "dark",
            "check": "mock-up",
            "message": "No mock-up.",
        }

    def test_json_without_findings_still_prints_the_object(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, terminal=False)
        report.write_findings([], FreshnessReportFormat.JSON, 9, 41)
        assert json.loads(out.getvalue()) == {"findings": [], "failures": 0, "notes": 0, "off": False}

    @pytest.mark.parametrize("terminal", [False, True])
    def test_the_off_capability_prints_its_message(self, monkeypatch: pytest.MonkeyPatch, terminal: bool) -> None:
        report, out = self._report(monkeypatch, terminal=terminal)
        report.write_off(FreshnessReportFormat.TEXT)
        assert FreshnessReport.OFF_MESSAGE == "No graphical interface declared: nothing to check."
        assert out.getvalue() == f"{FreshnessReport.OFF_MESSAGE}\n"

    def test_the_off_capability_in_json_is_an_object_with_off_true(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, terminal=False)
        report.write_off(FreshnessReportFormat.JSON)
        expected = {"findings": [], "failures": 0, "notes": 0, "off": True}
        assert out.getvalue() == json.dumps(expected, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
