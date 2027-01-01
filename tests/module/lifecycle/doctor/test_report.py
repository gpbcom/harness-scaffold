from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.manifest import DiagnosticManifests
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.tty import TtyProbe


def _check(
    status: CheckStatus,
    subject: str,
    detail: str,
    fix: Optional[str] = None,
    section: CheckSection = CheckSection.DRIFT,
) -> DoctorCheck:
    return DoctorCheck(section=section, status=status, subject=subject, detail=detail, fix=fix)


def _print(diagnostic: Diagnostic) -> str:
    probe = TtyProbe(interactive=False)
    roots = ScopeRoots(project=Path("project"), home=Path("home"))
    Doctor(roots, "1.2.3", console=TerminalConsole(probe=probe)).display(diagnostic)
    return probe.output.getvalue()


class TestReport:
    def test_the_tables_name_a_word_and_a_line_kind_for_every_status(self) -> None:
        assert Doctor.STATUS_WORDS == {
            CheckStatus.OK: "ok",
            CheckStatus.WARN: "warn",
            CheckStatus.FAIL: "FAIL",
            CheckStatus.INFO: "info",
        }
        assert Doctor.STATUS_LINES == {
            CheckStatus.OK: LineKind.DONE,
            CheckStatus.WARN: LineKind.WARNING,
            CheckStatus.FAIL: LineKind.FAILED,
            CheckStatus.INFO: LineKind.INFORMATION,
        }

    def test_the_section_titles_are_the_four_of_the_screen_and_the_git_host(self) -> None:
        assert Doctor.SECTION_TITLES == {
            CheckSection.PROJECT_SCOPE: "Project scope (.)",
            CheckSection.GLOBAL_SCOPE: "Global scope (~)",
            CheckSection.DRIFT: "Drift",
            CheckSection.BOTH_SCOPES: "Same file in both scopes",
            CheckSection.GIT_HOST: "Git host",
            CheckSection.TEAM: "Team",
            CheckSection.CAPTURE: "Capture",
        }

    def test_a_healthy_report_has_its_header_and_ends_with_the_healthy_line(self) -> None:
        output = _print(Diagnostic(engine_version="1.2.3"))
        lines = output.splitlines()
        assert lines[0] == "doctor: engine 1.2.3"
        assert lines[-1] == Doctor.HEALTHY == "Result: healthy"

    @pytest.mark.parametrize(
        ("status", "word"),
        [(CheckStatus.OK, "ok"), (CheckStatus.WARN, "warn"), (CheckStatus.FAIL, "FAIL"), (CheckStatus.INFO, "info")],
    )
    def test_a_check_is_a_line_with_its_status_word_its_subject_and_its_detail(
        self, status: CheckStatus, word: str
    ) -> None:
        output = _print(Diagnostic(engine_version="1", checks=[_check(status, "claude-code", "some detail")]))
        assert f"{word}  claude-code  some detail" in output

    def test_a_check_with_a_fix_prints_it_on_the_next_line(self) -> None:
        check = _check(CheckStatus.FAIL, "CLAUDE.md", "edited by hand", "Run hscaffold upgrade.")
        lines = _print(Diagnostic(engine_version="1", checks=[check])).splitlines()
        index = next(i for i, line in enumerate(lines) if "FAIL" in line and "CLAUDE.md" in line)
        assert "fix: Run hscaffold upgrade." in lines[index + 1]

    def test_a_check_without_a_fix_prints_no_fix_line(self) -> None:
        output = _print(Diagnostic(engine_version="1", checks=[_check(CheckStatus.OK, "overrides", "0 applied")]))
        assert "fix:" not in output

    def test_the_sections_come_in_their_order_with_their_titles(self) -> None:
        checks = [
            _check(CheckStatus.OK, "playwright", "contract passed", section=CheckSection.CAPTURE),
            _check(CheckStatus.OK, "ana", "Ana Martin, roles lead", section=CheckSection.TEAM),
            _check(CheckStatus.OK, "github", "account octocat", section=CheckSection.GIT_HOST),
            _check(CheckStatus.INFO, "a.md", "the project file wins", section=CheckSection.BOTH_SCOPES),
            _check(CheckStatus.FAIL, "b.md", "missing", section=CheckSection.DRIFT),
            _check(CheckStatus.OK, "claude-code", "installed", section=CheckSection.GLOBAL_SCOPE),
            _check(CheckStatus.OK, "claude-code", "installed", section=CheckSection.PROJECT_SCOPE),
        ]
        output = _print(Diagnostic(engine_version="1", checks=checks))
        titles = [Doctor.SECTION_TITLES[section] for section in CheckSection]
        positions = {title: output.index(title) for title in titles}
        assert (
            positions["Project scope (.)"]
            < positions["Global scope (~)"]
            < positions["Drift"]
            < positions["Same file in both scopes"]
            < positions["Git host"]
            < positions["Team"]
        )

    def test_a_listed_scope_prints_its_manifest_even_without_a_check(self) -> None:
        output = _print(
            Diagnostic(engine_version="1", manifests=DiagnosticManifests(project=".hscaffold/manifest.json"))
        )
        assert "Project scope (.)" in output
        assert "  manifest .hscaffold/manifest.json" in output
        assert "Global scope (~)" not in output

    @pytest.mark.parametrize("section", [CheckSection.DRIFT, CheckSection.BOTH_SCOPES])
    def test_a_section_without_checks_is_not_printed(self, section: CheckSection) -> None:
        output = _print(
            Diagnostic(engine_version="1", manifests=DiagnosticManifests(project=".hscaffold/manifest.json"))
        )
        assert Doctor.SECTION_TITLES[section] not in output

    def test_a_usage_error_is_a_failed_line_then_its_fix_as_the_next_step(self) -> None:
        diagnostic = Diagnostic(
            engine_version="1", usage_error="Nothing is installed.", usage_fix="Run: hscaffold upgrade"
        )
        lines = _print(diagnostic).splitlines()
        index = next(i for i, line in enumerate(lines) if "Nothing is installed." in line)
        assert "Run: hscaffold upgrade" in lines[index + 1]
        assert lines[-1] == "Result: 0 problems, 0 warnings, exit code 2"

    def test_the_result_line_counts_problems_and_warnings_with_the_exit_code(self) -> None:
        checks = [
            _check(CheckStatus.FAIL, "a.md", "missing", "Run hscaffold upgrade."),
            _check(CheckStatus.FAIL, "b.md", "missing", "Run hscaffold upgrade."),
            _check(CheckStatus.WARN, "claude-code", "not installed on this machine"),
        ]
        output = _print(Diagnostic(engine_version="1", checks=checks))
        assert output.splitlines()[-1] == "Result: 2 problems, 1 warnings, exit code 1"

    def test_warnings_alone_end_with_exit_code_zero(self) -> None:
        output = _print(Diagnostic(engine_version="1", checks=[_check(CheckStatus.WARN, "t", "d")]))
        assert output.splitlines()[-1] == "Result: 0 problems, 1 warnings, exit code 0"

    def test_the_plain_output_holds_no_escape_character(self) -> None:
        output = _print(Diagnostic(engine_version="1", checks=[_check(CheckStatus.FAIL, "a.md", "missing", "Fix.")]))
        assert "\x1b" not in output

    def test_the_same_diagnostic_prints_the_same_report_twice(self) -> None:
        diagnostic = Diagnostic(engine_version="1", checks=[_check(CheckStatus.WARN, "t", "d")])
        assert _print(diagnostic) == _print(diagnostic)
