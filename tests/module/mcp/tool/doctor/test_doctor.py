from __future__ import annotations

# Standard library imports
import asyncio
import io
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.mcp.tool.doctor.doctor import DoctorTool
from tests.module.lifecycle.doctor.helpers import VERSION
from tests.module.lifecycle.doctor.team.helpers import ACCOUNTS, a_login, a_team_doctor, team_yaml
from tests.module.lifecycle.doctor.team.people_host import PeopleHost
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup


def a_lookup(roots: ScopeRoots) -> FixedLookup:
    return FixedLookup({"claude-code": EchoAdapter()}, roots.project / "templates")


class TestDoctorTool:
    def test_it_is_the_doctor_operation_and_answers_a_diagnostic(self) -> None:
        assert DoctorTool.OPERATION is McpOperation.DOCTOR
        assert DoctorTool.OUTPUT_MODEL is Diagnostic

    def test_the_answer_is_the_diagnostic_of_the_doctor_and_nothing_is_printed(
        self, roots: ScopeRoots, run_read_only: Callable, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = DoctorTool(roots, VERSION, lookup=a_lookup(roots))

        diagnostic = run_read_only(tool.answer(McpToolArguments()))

        captured = capsys.readouterr()
        console = TerminalConsole(ModeProbe(environment={}, stdout=io.StringIO(), plain=True))
        expected = asyncio.run(Doctor(roots, VERSION, lookup=a_lookup(roots), console=console).diagnose())
        assert diagnostic == expected
        assert "project" in diagnostic.manifests.model_dump(by_alias=True, exclude_none=True)
        assert captured.out == ""
        assert "Result:" not in captured.err

    def test_the_scope_argument_limits_the_diagnosis(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        tool = DoctorTool(roots, VERSION, lookup=a_lookup(roots))

        diagnostic = run_read_only(tool.answer(McpToolArguments(scope=AiToolScope.GLOBAL)))

        assert diagnostic.manifests.model_dump(by_alias=True, exclude_none=True) == {}
        assert diagnostic.usage_error == "Nothing is installed in the global scope."

    def test_it_never_records_who_runs_it(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        harness = roots.project / "harness.yaml"
        text = harness.read_text(encoding="utf-8").replace("host: plain", "host: github")
        harness.write_text(text + team_yaml(), encoding="utf-8")
        team_doctor, _ = a_team_doctor(roots, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))

        diagnostic = run_read_only(DoctorTool(roots, VERSION, lookup=team_doctor.lookup).answer(McpToolArguments()))

        assert any("Ana Martin" in f"{check.subject} {check.detail}" for check in diagnostic.checks)
        assert PersonalSettingsFile(home=roots.home).read().team.me is None
