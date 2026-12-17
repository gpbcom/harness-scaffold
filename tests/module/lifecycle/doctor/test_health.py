from __future__ import annotations

import asyncio

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import a_doctor, snapshot


class TestDoctorHealth:
    def test_a_healthy_project_exits_with_success_and_says_healthy(self, healthy: ScopeRoots) -> None:
        doctor, probe = a_doctor(healthy)
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS
        assert "Result: healthy" in probe.output.getvalue()

    def test_a_healthy_project_has_no_problem_and_no_warning(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert (diagnostic.problems, diagnostic.warnings) == (0, 0)
        assert diagnostic.usage_error is None
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_the_manifest_of_the_project_scope_is_listed(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert diagnostic.manifests == {"project": ".hscaffold/manifest.json"}

    def test_the_tool_line_counts_its_managed_files(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        tool = [check for check in diagnostic.checks if check.subject == "claude-code"]
        assert len(tool) == 1
        assert tool[0].section == CheckSection.PROJECT_SCOPE
        assert tool[0].status == CheckStatus.OK
        assert tool[0].detail == "installed 1.0.0, 2 managed files"

    def test_the_overrides_line_counts_zero_applied_without_overrides(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        line = [check for check in diagnostic.checks if check.subject == "overrides"]
        assert [(check.status, check.detail) for check in line] == [(CheckStatus.OK, "0 applied")]

    def test_a_tool_that_is_not_installed_is_a_warning_with_exit_success(self, healthy: ScopeRoots) -> None:
        doctor, probe = a_doctor(healthy, availability=ToolAvailability(installed=False))
        diagnostic = asyncio.run(doctor.diagnose())
        tool = [check for check in diagnostic.checks if check.subject == "claude-code"]
        assert [(check.status, check.detail) for check in tool] == [(CheckStatus.WARN, "not installed on this machine")]
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS
        assert "Result: 0 problems, 1 warnings, exit code 0" in probe.output.getvalue()

    def test_a_lack_is_a_warning_with_its_message_and_exit_success(self, healthy: ScopeRoots) -> None:
        lack = Lack(capability=AdapterCapability.HOOKS, replacement="a script", message="No hooks in this tool.")
        doctor, _ = a_doctor(healthy, lacks=[lack])
        diagnostic = asyncio.run(doctor.diagnose())
        warnings = [check for check in diagnostic.checks if check.status == CheckStatus.WARN]
        assert [(check.subject, check.detail) for check in warnings] == [("claude-code", "No hooks in this tool.")]
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS

    def test_a_missing_harness_yaml_is_no_error_and_leaves_the_tool_lines_out(self, healthy: ScopeRoots) -> None:
        (healthy.project / "harness.yaml").unlink()
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert diagnostic.usage_error is None
        assert not [check for check in diagnostic.checks if check.subject == "claude-code"]
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_doctor_writes_nothing(self, both_scopes: ScopeRoots) -> None:
        before = (snapshot(both_scopes.project), snapshot(both_scopes.home))
        asyncio.run(a_doctor(both_scopes)[0].doctor())
        assert (snapshot(both_scopes.project), snapshot(both_scopes.home)) == before

    def test_two_runs_print_the_same_report(self, both_scopes: ScopeRoots) -> None:
        first_doctor, first = a_doctor(both_scopes)
        second_doctor, second = a_doctor(both_scopes)
        asyncio.run(first_doctor.doctor())
        asyncio.run(second_doctor.doctor())
        assert first.output.getvalue() == second.output.getvalue()
        assert first.output.getvalue() != ""
