from __future__ import annotations

import asyncio
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, a_doctor

COMMANDS = ("install", "format", "lint", "typecheck", "test")
REPLACEMENTS: Dict[str, str] = {
    "install": "nothing is installed",
    "format": "files are left as they are",
    "lint": "the check is skipped",
    "typecheck": "the check is skipped",
    "test": "the check is skipped",
}


def _entry(language: str, declared: Tuple[str, ...]) -> str:
    """Write the ``languages`` section with one entry declaring the given commands."""
    if not declared:
        return f"languages:\n- id: {language}\n"
    lines = [f"languages:\n- id: {language}\n  commands:\n"]
    for name in declared:
        lines.append(f'    {name}:\n      command: "run {name}"\n      working-folder: "."\n')
    return "".join(lines)


def _rewrite(roots: ScopeRoots, language: str, declared: Tuple[str, ...]) -> None:
    """Rewrite the harness.yaml of the project with one language entry."""
    text = HARNESS_YAML.replace("languages:\n- python\n", _entry(language, declared))
    (roots.project / "harness.yaml").write_text(text, encoding="utf-8")


def _pack_lines(roots: ScopeRoots, subject: str, drift_only: bool = False) -> List[Tuple[str, str, Optional[str]]]:
    """Diagnose the project and return the lines of a pack as (status, detail, fix)."""
    diagnostic = asyncio.run(a_doctor(roots, drift_only=drift_only)[0].diagnose())
    return [
        (check.status.value, check.detail, check.fix)
        for check in diagnostic.checks
        if check.subject == subject and check.section == CheckSection.PROJECT_SCOPE
    ]


class TestDoctorPackLack:
    def test_each_undeclared_command_is_one_warning_with_its_message(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "generic", ())
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        warnings = [check for check in diagnostic.checks if check.status == CheckStatus.WARN]
        expected = {
            ("generic", f"The generic pack has no {name} command in harness.yaml: {REPLACEMENTS[name]}.")
            for name in COMMANDS
        }
        assert len(warnings) == len(COMMANDS)
        assert {(check.subject, check.detail) for check in warnings} == expected
        assert all(check.section == CheckSection.PROJECT_SCOPE for check in warnings)

    def test_the_lacks_leave_the_exit_code_at_success(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "generic", ())
        doctor, probe = a_doctor(healthy)
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS
        assert "The generic pack has no lint command in harness.yaml: the check is skipped." in probe.output.getvalue()

    def test_only_the_undeclared_commands_are_reported(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "generic", ("install", "format", "lint"))
        details = {detail for _, detail, _ in _pack_lines(healthy, "generic")}
        assert details == {
            "The generic pack has no typecheck command in harness.yaml: the check is skipped.",
            "The generic pack has no test command in harness.yaml: the check is skipped.",
        }

    def test_no_line_is_written_when_the_five_commands_are_declared(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "generic", COMMANDS)
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert not [check for check in diagnostic.checks if check.subject == "generic"]
        assert (diagnostic.problems, diagnostic.warnings) == (0, 0)

    def test_a_healthy_python_project_has_no_warning_and_no_pack_line(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert (diagnostic.problems, diagnostic.warnings) == (0, 0)
        assert {check.subject for check in diagnostic.checks} == {"claude-code", "overrides", "github", "sandbox"}
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_drift_only_reports_no_pack_line(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "generic", ())
        assert _pack_lines(healthy, "generic", drift_only=True) == []

    def test_a_project_scope_that_is_not_installed_reports_no_pack_line(self, roots: ScopeRoots) -> None:
        _rewrite(roots, "generic", ())
        assert _pack_lines(roots, "generic") == []

    def test_a_python_entry_with_commands_is_a_failure_with_its_cause_and_its_fix(self, healthy: ScopeRoots) -> None:
        _rewrite(healthy, "python", ("lint",))
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        lines = [check for check in diagnostic.checks if check.subject == "python"]
        assert len(lines) == 1
        assert lines[0].status == CheckStatus.FAIL
        assert lines[0].section == CheckSection.PROJECT_SCOPE
        assert lines[0].detail
        assert lines[0].fix
        assert diagnostic.problems >= 1

    @pytest.mark.parametrize("language", ["nosuchlanguage", "ruby-on-rails"])
    def test_a_language_whose_pack_is_not_installed_adds_no_line_and_raises_nothing(
        self, healthy: ScopeRoots, language: str
    ) -> None:
        _rewrite(healthy, language, ())
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert not [check for check in diagnostic.checks if check.subject == language]
        assert (diagnostic.problems, diagnostic.warnings) == (0, 0)
        assert diagnostic.exit_code == ExitCode.SUCCESS
