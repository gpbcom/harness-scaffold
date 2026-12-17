from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems
from hscaffold.module.setup.check.verification.verification import SetupVerification

VERSION = "1.2.3"
HARNESS_YAML = (
    "project:\n"
    "  name: acme-api\n"
    "  description: Billing API for Acme\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "  main-branch: main\n"
    "  development-branch: develop\n"
    "project-management:\n"
    "  tool: jira\n"
    "  site: https://acme.atlassian.net\n"
    "  project: PRJ\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
    "modules:\n"
    "  tickets: true\n"
    "  specs: true\n"
    "  board: true\n"
    "  rules: true\n"
    "  qa: false\n"
)
FILES: Dict[str, bytes] = {"CLAUDE.md": b"# Project\n", ".claude/agents/planner.md": b"# Planner\n"}


def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
    result: Dict[str, Tuple[bytes, int]] = {}
    for path in sorted(root.rglob("*")):
        data = path.read_bytes() if path.is_file() else b""
        result[path.relative_to(root).as_posix()] = (data, path.stat().st_mtime_ns)
    return result


class TestSetupVerification:
    @pytest.fixture
    def roots(self, tmp_path: Path) -> ScopeRoots:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        return ScopeRoots(project=project, home=home)

    @pytest.fixture
    def healthy(self, roots: ScopeRoots) -> ScopeRoots:
        (roots.project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        batch = [
            (
                ManagedFile.model_validate(
                    {
                        "path": path,
                        "tool": "claude-code",
                        "kind": ManagedFileKind("rule"),
                        "template": f"rule/{path}.j2",
                    }
                ),
                content,
            )
            for path, content in FILES.items()
        ]
        Generation(roots.project, AiToolScope.PROJECT, VERSION).generate(batch)
        return roots

    def test_a_healthy_project_verifies_with_exit_success(self, healthy: ScopeRoots) -> None:
        diagnostic = asyncio.run(SetupVerification(healthy, VERSION).verify())
        assert diagnostic.exit_code == ExitCode.SUCCESS

    def test_a_healthy_project_has_no_problem_and_check_does_not_raise(self, healthy: ScopeRoots) -> None:
        verification = SetupVerification(healthy, VERSION)
        diagnostic = asyncio.run(verification.verify())
        assert verification.problems(diagnostic) == []
        verification.check(diagnostic)

    def test_a_file_edited_after_the_generation_is_a_problem_naming_it_with_its_fix(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_text("# Edited by hand\n", encoding="utf-8")
        verification = SetupVerification(healthy, VERSION)
        problems = verification.problems(asyncio.run(verification.verify()))
        assert len(problems) == 1
        assert "CLAUDE.md" in problems[0][0]
        assert problems[0][1]

    def test_check_raises_with_the_count_of_problems_in_its_cause(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_text("# Edited by hand\n", encoding="utf-8")
        verification = SetupVerification(healthy, VERSION)
        with pytest.raises(SESetupVerificationProblems) as raised:
            verification.check(asyncio.run(verification.verify()))
        assert raised.value.cause == "hscaffold doctor found 1 problem."
        assert raised.value.action == "Fix the problems listed, then run hscaffold doctor."

    def test_check_counts_several_problems_in_the_plural(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_text("# Edited by hand\n", encoding="utf-8")
        (healthy.project / ".claude" / "agents" / "planner.md").unlink()
        verification = SetupVerification(healthy, VERSION)
        with pytest.raises(SESetupVerificationProblems) as raised:
            verification.check(asyncio.run(verification.verify()))
        assert raised.value.cause == "hscaffold doctor found 2 problems."

    def test_a_folder_with_nothing_installed_gives_the_usage_error_first(self, roots: ScopeRoots) -> None:
        verification = SetupVerification(roots, VERSION)
        diagnostic = asyncio.run(verification.verify())
        problems = verification.problems(diagnostic)
        assert diagnostic.usage_error
        assert problems[0] == (diagnostic.usage_error, diagnostic.usage_fix or "")
        with pytest.raises(SESetupVerificationProblems):
            verification.check(diagnostic)

    def test_the_arguments_are_kept_and_the_toolset_defaults(self, roots: ScopeRoots) -> None:
        verification = SetupVerification(roots, VERSION)
        assert verification.roots == roots
        assert verification.engine_version == VERSION
        assert verification.toolset is not None

    def test_verify_writes_no_file(self, healthy: ScopeRoots) -> None:
        (healthy.project / "CLAUDE.md").write_text("# Edited by hand\n", encoding="utf-8")
        before = (snapshot(healthy.project), snapshot(healthy.home))
        asyncio.run(SetupVerification(healthy, VERSION).verify())
        assert (snapshot(healthy.project), snapshot(healthy.home)) == before
