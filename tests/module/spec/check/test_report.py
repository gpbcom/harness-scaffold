from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.check import SpecCheck


class TestCheckReport:
    ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

    def _console(
        self,
        monkeypatch: pytest.MonkeyPatch,
        plain: bool,
        width: int = 120,
        tty: bool = True,
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: tty)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        environment: Dict[str, str] = {"COLUMNS": str(width), "TERM": "xterm-256color"}
        if plain:
            environment["NO_COLOR"] = "1"
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
        return TerminalConsole(probe), out

    def _check(self, console: TerminalConsole) -> SpecCheck:
        roots = ScopeRoots(project=Path.cwd(), home=Path.home())
        return SpecCheck(roots, "docs/specs", console)

    def _finding(self, page: str, line: int, check: str, message: str) -> SpecFinding:
        return SpecFinding(page=page, line=line, check=SpecCheckName(check), message=message)

    def _five(self) -> List[SpecFinding]:
        return [
            self._finding("docs/a.md", 3, "sections", "A section is missing."),
            self._finding("docs/a.md", 9, "ids", "The id is wrong."),
            self._finding("docs/b.md", 1, "links", "The link is broken."),
            self._finding("docs/c.md", 12, "navigation", "The page is not listed."),
            self._finding("docs/c.md", 40, "flowcharts", "The chart is invalid."),
        ]

    def _rich(self, monkeypatch: pytest.MonkeyPatch, findings: List[SpecFinding], pages: int = 214) -> str:
        console, out = self._console(monkeypatch, plain=False)
        self._check(console).write_report(pages, 9, findings)
        return " ".join(self.ANSI.sub("", out.getvalue()).split())

    def _plain(
        self,
        monkeypatch: pytest.MonkeyPatch,
        findings: List[SpecFinding],
        width: int = 120,
        tty: bool = True,
    ) -> str:
        console, out = self._console(monkeypatch, plain=True, width=width, tty=tty)
        self._check(console).write_report(214, 9, findings)
        return out.getvalue()

    def _plain_line(self, finding: SpecFinding) -> str:
        return f"FAIL  {finding.page}  line {finding.line}  {finding.check.value}  {finding.message}"

    def _line(self, finding: SpecFinding) -> str:
        return f"  line {finding.line:<5}{finding.check.value:<12}{finding.message}"

    def test_the_order_lists_the_checks_and_the_minimum_width_is_80(self) -> None:
        assert [name.value for name in SpecCheck.ORDER] == [
            "sections",
            "ids",
            "links",
            "navigation",
            "flowcharts",
            "releases",
        ]
        assert SpecCheck.WIDTH_COLS_MIN == 80

    @pytest.mark.parametrize("tty", [True, False])
    def test_plain_mode_with_no_finding_prints_nothing_at_all(self, monkeypatch: pytest.MonkeyPatch, tty: bool) -> None:
        assert self._plain(monkeypatch, [], tty=tty) == ""

    def test_plain_mode_prints_one_line_per_finding_starting_with_fail(self, monkeypatch: pytest.MonkeyPatch) -> None:
        findings = self._five()[:2]
        lines = self._plain(monkeypatch, findings, tty=False).splitlines()
        assert lines == [self._plain_line(finding) for finding in findings]

    def test_plain_mode_has_no_icon_header_or_summary(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self._plain(monkeypatch, self._five())
        assert "\x1b" not in shown
        assert all(line.startswith("FAIL  ") for line in shown.splitlines())
        for word in ("Checking", "Checks", "Result", "Exit code", "❌", "📚"):
            assert word not in shown

    def test_a_plain_terminal_under_80_columns_gives_the_page_its_own_line(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        findings = self._five()[:2]
        shown = self._plain(monkeypatch, findings, width=60)
        assert shown.splitlines() == [
            "FAIL  docs/a.md",
            self._line(findings[0]),
            "FAIL  docs/a.md",
            self._line(findings[1]),
        ]

    def test_a_plain_terminal_of_80_columns_keeps_one_line_per_finding(self, monkeypatch: pytest.MonkeyPatch) -> None:
        finding = self._five()[0]
        shown = self._plain(monkeypatch, [finding], width=80)
        assert shown.splitlines() == [self._plain_line(finding)]

    def test_rich_mode_prints_the_header_with_the_command_icon(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console, _ = self._console(monkeypatch, plain=False)
        icon = console.theme.command_icon("spec")
        shown = self._rich(monkeypatch, self._five())
        assert shown.startswith(f"{icon} Checking docs/specs 214 pages, 9 kinds")

    def test_rich_mode_prints_one_fail_line_per_page_and_each_finding(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self._rich(monkeypatch, self._five())
        for page in ("docs/a.md", "docs/b.md", "docs/c.md"):
            assert shown.count(f"❌ FAIL {page}") == 1
        for finding in self._five():
            assert " ".join(self._line(finding).split()) in shown
        assert shown.index("❌ FAIL docs/a.md") < shown.index("The id is wrong.")
        assert shown.index("The id is wrong.") < shown.index("❌ FAIL docs/b.md")

    def test_rich_mode_prints_the_counts_in_the_fixed_order_with_the_zeros(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        findings = [self._finding("docs/a.md", 1, "links", "The link is broken.")]
        shown = self._rich(monkeypatch, findings)
        assert "Checks sections 0 ids 0 links 1 navigation 0 flowcharts 0" in shown

    def test_rich_mode_prints_every_count_and_the_result(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self._rich(monkeypatch, self._five())
        assert "Checks sections 1 ids 1 links 1 navigation 1 flowcharts 1" in shown
        assert shown.endswith("❌ Result FAIL: 5 breaches in 3 pages. Exit code 1.")

    def test_rich_mode_with_no_finding_prints_the_header_and_an_ok_result(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        shown = self._rich(monkeypatch, [])
        assert "Checking docs/specs 214 pages, 9 kinds" in shown
        assert shown.endswith("✅ Result ok: 214 pages, no breach. Exit code 0.")
        assert "FAIL" not in shown
        assert "Checks" not in shown

    def test_one_breach_in_one_page_is_written_in_the_singular(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self._rich(monkeypatch, self._five()[:1])
        assert shown.endswith("❌ Result FAIL: 1 breach in 1 page. Exit code 1.")

    @pytest.mark.parametrize("width", [120, 90])
    def test_rich_mode_ignores_the_plain_layout(self, monkeypatch: pytest.MonkeyPatch, width: int) -> None:
        console, out = self._console(monkeypatch, plain=False, width=width)
        self._check(console).write_report(3, 2, self._five()[:1])
        assert "\x1b" in out.getvalue()
