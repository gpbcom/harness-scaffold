from __future__ import annotations

import asyncio

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import a_doctor


class TestDoctorScopes:
    def test_both_scopes_are_examined_by_default_and_both_manifests_listed(self, both_scopes: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(both_scopes)[0].diagnose())
        assert diagnostic.manifests.model_dump() == {
            "project": ".hscaffold/manifest.json",
            "global": ".hscaffold/manifest.json",
        }

    def test_a_file_in_both_scopes_is_an_info_saying_the_project_file_wins(self, both_scopes: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(both_scopes)[0].diagnose())
        both = [check for check in diagnostic.checks if check.section == CheckSection.BOTH_SCOPES]
        assert [(check.status, check.subject, check.detail) for check in both] == [
            (CheckStatus.INFO, "CLAUDE.md", "the project file wins")
        ]
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_the_global_scope_alone_reports_only_the_global_manifest(self, both_scopes: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(both_scopes, scope=AiToolScope.GLOBAL)[0].diagnose())
        assert diagnostic.manifests.model_dump() == {"global": ".hscaffold/manifest.json"}
        sections = {check.section for check in diagnostic.checks}
        assert CheckSection.PROJECT_SCOPE not in sections
        assert CheckSection.BOTH_SCOPES not in sections

    def test_drift_only_keeps_only_the_drift_checks(self, both_scopes: ScopeRoots) -> None:
        (both_scopes.project / "CLAUDE.md").write_bytes(b"# Edited by hand\n")
        diagnostic = asyncio.run(a_doctor(both_scopes, drift_only=True)[0].diagnose())
        assert {check.section for check in diagnostic.checks} == {CheckSection.DRIFT}
        assert [check.subject for check in diagnostic.checks] == ["CLAUDE.md"]

    def test_drift_only_on_a_clean_project_has_no_check(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy, drift_only=True)[0].diagnose())
        assert diagnostic.checks == []
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_a_drift_in_the_global_scope_is_found_there(self, both_scopes: ScopeRoots) -> None:
        (both_scopes.home / "global.md").write_bytes(b"# Edited by hand\n")
        diagnostic = asyncio.run(a_doctor(both_scopes)[0].diagnose())
        fails = [check for check in diagnostic.checks if check.status == CheckStatus.FAIL]
        assert [(check.section, check.subject) for check in fails] == [(CheckSection.DRIFT, "global.md")]

    def test_nothing_installed_is_a_usage_error_naming_both_scopes(self, roots: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(roots)[0].diagnose())
        assert diagnostic.usage_error == "Nothing is installed in the project or global scope."
        assert diagnostic.usage_fix == "Run: hscaffold upgrade"
        assert diagnostic.manifests.model_dump() == {}
        assert diagnostic.exit_code == ExitCode.USAGE

    def test_nothing_installed_in_one_scope_names_that_scope(self, both_scopes: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(both_scopes, scope=AiToolScope.GLOBAL)[0].diagnose())
        assert diagnostic.usage_error is None
        (both_scopes.home / ".hscaffold" / "manifest.json").unlink()
        diagnostic = asyncio.run(a_doctor(both_scopes, scope=AiToolScope.GLOBAL)[0].diagnose())
        assert diagnostic.usage_error == "Nothing is installed in the global scope."

    def test_nothing_installed_exits_with_usage_and_prints_the_next_step(self, roots: ScopeRoots) -> None:
        doctor, probe = a_doctor(roots)
        assert asyncio.run(doctor.doctor()) == ExitCode.USAGE
        output = probe.output.getvalue()
        assert "Nothing is installed in the project or global scope." in output
        assert "Run: hscaffold upgrade" in output
        assert "Result: 0 problems, 0 warnings, exit code 2" in output

    def test_a_missing_manifest_in_one_scope_is_no_error_when_the_other_is_installed(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert diagnostic.usage_error is None
        assert "global" not in diagnostic.manifests.model_dump()
