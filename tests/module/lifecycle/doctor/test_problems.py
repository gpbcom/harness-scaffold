from __future__ import annotations

import asyncio
from typing import List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import DRIFT_FIX, a_doctor


def _fails(checks: List[DoctorCheck]) -> List[DoctorCheck]:
    return [check for check in checks if check.status == CheckStatus.FAIL]


class TestDoctorProblems:
    def test_a_hand_edited_file_is_a_drift_failure_naming_its_path_and_its_fix(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_bytes(b"# Edited by hand\n")
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        fails = _fails(diagnostic.checks)
        assert len(fails) == 1
        assert fails[0].section == CheckSection.DRIFT
        assert fails[0].subject == "CLAUDE.md"
        assert fails[0].detail == "edited by hand"
        assert fails[0].fix == DRIFT_FIX
        assert diagnostic.exit_code == ExitCode.FAILURE

    def test_a_hand_edited_file_exits_with_failure_and_prints_its_fix_on_the_next_line(
        self, healthy: ScopeRoots
    ) -> None:
        (healthy.project / "CLAUDE.md").write_bytes(b"# Edited by hand\n")
        doctor, probe = a_doctor(healthy)
        assert asyncio.run(doctor.doctor()) == ExitCode.FAILURE
        lines = probe.output.getvalue().splitlines()
        index = next(i for i, line in enumerate(lines) if "FAIL" in line and "CLAUDE.md" in line)
        assert f"fix: {DRIFT_FIX}" in " ".join(lines[index + 1 :]).replace("  ", " ")
        assert "Result: 1 problems, 0 warnings, exit code 1" in probe.output.getvalue()

    def test_a_hand_edited_file_is_never_overwritten(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_bytes(b"# Edited by hand\n")
        asyncio.run(a_doctor(healthy)[0].doctor())
        assert (healthy.project / "CLAUDE.md").read_bytes() == b"# Edited by hand\n"

    def test_a_missing_managed_file_is_a_drift_failure_with_its_fix(self, healthy: ScopeRoots) -> None:
        (healthy.project / ".claude" / "agents" / "planner.md").unlink()
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        fails = _fails(diagnostic.checks)
        assert [(check.section, check.subject, check.detail) for check in fails] == [
            (CheckSection.DRIFT, ".claude/agents/planner.md", "missing")
        ]
        assert fails[0].fix == "Run hscaffold upgrade."
        assert diagnostic.exit_code == ExitCode.FAILURE

    def test_an_orphan_override_is_a_failure_with_its_fix(self, healthy: ScopeRoots) -> None:
        orphan = healthy.project / ".hscaffold" / "overrides" / "nothing.md"
        orphan.parent.mkdir(parents=True)
        orphan.write_bytes(b"# Mine\n")
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        fails = _fails(diagnostic.checks)
        assert [(check.subject, check.detail) for check in fails] == [
            (".hscaffold/overrides/nothing.md", "orphan override")
        ]
        assert fails[0].fix == "Remove it, or add the managed file it overrides, then run hscaffold upgrade."
        assert diagnostic.exit_code == ExitCode.FAILURE

    def test_an_override_of_a_managed_file_is_applied_and_no_problem(self, healthy: ScopeRoots) -> None:
        override = healthy.project / ".hscaffold" / "overrides" / "CLAUDE.md"
        override.parent.mkdir(parents=True)
        override.write_bytes(b"# Mine\n")
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        line = [check for check in diagnostic.checks if check.subject == "overrides"]
        assert [(check.status, check.detail) for check in line] == [(CheckStatus.OK, "1 applied")]
        assert diagnostic.problems == 0

    def test_an_unreadable_manifest_is_a_failure_in_its_scope_with_its_fix(self, healthy: ScopeRoots) -> None:
        (healthy.project / ".hscaffold" / "manifest.json").write_text("{not json", encoding="utf-8")
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        fails = _fails(diagnostic.checks)
        assert len(fails) == 1
        assert fails[0].section == CheckSection.PROJECT_SCOPE
        assert "manifest.json" in fails[0].subject
        assert fails[0].detail == "unreadable"
        assert fails[0].fix == "Fix or remove the manifest, then run hscaffold upgrade."
        assert diagnostic.usage_error is None
        assert diagnostic.exit_code == ExitCode.FAILURE

    def test_an_invalid_harness_yaml_exits_with_usage_and_still_lists_the_manifests(self, healthy: ScopeRoots) -> None:
        (healthy.project / "harness.yaml").write_text("project: [unclosed\n", encoding="utf-8")
        doctor, probe = a_doctor(healthy)
        diagnostic = asyncio.run(doctor.diagnose())
        assert diagnostic.usage_error
        assert diagnostic.usage_fix
        assert diagnostic.manifests.model_dump() == {"project": ".hscaffold/manifest.json"}
        assert not [check for check in diagnostic.checks if check.subject == "claude-code"]
        assert asyncio.run(doctor.doctor()) == ExitCode.USAGE
        assert ".hscaffold/manifest.json" in probe.output.getvalue()

    def test_a_harness_yaml_that_breaks_a_rule_exits_with_usage(self, healthy: ScopeRoots) -> None:
        (healthy.project / "harness.yaml").write_text("colour: blue\n", encoding="utf-8")
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        assert diagnostic.exit_code == ExitCode.USAGE
        assert diagnostic.manifests.model_dump() == {"project": ".hscaffold/manifest.json"}
