from __future__ import annotations

import asyncio
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.mcp.library.library import McpLibrary
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, held_registry
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

ABSENT = "hscaffold_absent_library"
PRESENT = "json"


def _doctor(roots: ScopeRoots, library: McpLibrary, drift_only: bool = False) -> Tuple[Doctor, TtyProbe]:
    """Build a doctor on real folders with the given library probe."""
    probe = TtyProbe(interactive=False)
    lookup = FixedLookup(
        {"claude-code": EchoAdapter((), None, ())},
        roots.project / "templates",
        held_registry(roots.project.parent / "git-site"),
    )
    doctor = Doctor(
        roots,
        VERSION,
        drift_only=drift_only,
        lookup=lookup,
        console=TerminalConsole(probe=probe),
        library=library,
    )
    return doctor, probe


def _diagnose(roots: ScopeRoots, library: McpLibrary, drift_only: bool = False) -> Diagnostic:
    """Diagnose the project with the given library probe."""
    return asyncio.run(_doctor(roots, library, drift_only)[0].diagnose())


def _mcp_lines(diagnostic: Diagnostic) -> List[DoctorCheck]:
    """Return the lines of the report about the MCP library."""
    return [check for check in diagnostic.checks if check.subject == "mcp"]


class TestDoctorMcpLack:
    def test_a_missing_library_is_one_information_line_of_the_project_scope(self, healthy: ScopeRoots) -> None:
        lines = _mcp_lines(_diagnose(healthy, McpLibrary(module=ABSENT)))
        assert len(lines) == 1
        assert lines[0].section == CheckSection.PROJECT_SCOPE
        assert lines[0].status == CheckStatus.INFO
        assert lines[0].detail == "the MCP library is not installed, so hscaffold mcp serve cannot run"
        assert lines[0].fix == "Run: pip install 'harness-scaffold[mcp]'"

    @pytest.mark.parametrize("language", ["python", "generic"])
    def test_a_missing_library_changes_neither_the_exit_code_nor_the_counts(
        self, healthy: ScopeRoots, language: str
    ) -> None:
        text = HARNESS_YAML.replace("- python\n", f"- {language}\n")
        (healthy.project / "harness.yaml").write_text(text, encoding="utf-8")
        with_library = _diagnose(healthy, McpLibrary(module=PRESENT))
        without_library = _diagnose(healthy, McpLibrary(module=ABSENT))
        assert without_library.exit_code == with_library.exit_code == ExitCode.SUCCESS
        assert without_library.warnings == with_library.warnings
        assert without_library.problems == with_library.problems
        assert [check for check in without_library.checks if check.subject != "mcp"] == with_library.checks

    def test_the_printed_report_shows_the_line_and_its_fix(self, healthy: ScopeRoots) -> None:
        doctor, probe = _doctor(healthy, McpLibrary(module=ABSENT))
        doctor.display(asyncio.run(doctor.diagnose()))
        printed = probe.output.getvalue()
        assert "mcp  the MCP library is not installed, so hscaffold mcp serve cannot run" in printed
        assert "harness-scaffold[mcp]" in printed

    def test_the_installed_library_adds_no_line(self, healthy: ScopeRoots) -> None:
        assert _mcp_lines(_diagnose(healthy, McpLibrary())) == []

    def test_drift_only_adds_no_line(self, healthy: ScopeRoots) -> None:
        assert _mcp_lines(_diagnose(healthy, McpLibrary(module=ABSENT), drift_only=True)) == []
