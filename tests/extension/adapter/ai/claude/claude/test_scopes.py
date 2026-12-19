from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.extension.adapter.ai.claude.project_only import ClaudeCodeProjectOnlyAdapter


class TestClaudeCodeAdapterScopes:
    def test_the_scopes_are_the_project_then_the_global_one(self) -> None:
        assert ClaudeCodeAdapter().scopes() == [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(ClaudeCodeAdapter.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root="~/.claude", kinds=list(ClaudeCodeAdapter.GLOBAL_KINDS)),
        ]

    @pytest.mark.parametrize(
        ("kind", "name", "scope", "expected"),
        [
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.PROJECT, "CLAUDE.md"),
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.GLOBAL, "CLAUDE.md"),
            (FileKind.AGENT, "reviewer", AiToolScope.PROJECT, ".claude/agents/reviewer.md"),
            (FileKind.AGENT, "reviewer", AiToolScope.GLOBAL, "agents/reviewer.md"),
            (FileKind.SKILL, "board", AiToolScope.PROJECT, ".claude/skills/board/SKILL.md"),
            (FileKind.SKILL, "board", AiToolScope.GLOBAL, "skills/board/SKILL.md"),
            (FileKind.COMMAND, "plan", AiToolScope.PROJECT, ".claude/commands/plan.md"),
            (FileKind.COMMAND, "plan", AiToolScope.GLOBAL, "commands/plan.md"),
            (FileKind.HOOK, "guard-git", AiToolScope.PROJECT, ".claude/settings.json"),
            (FileKind.HOOK, "guard-confirm", AiToolScope.PROJECT, ".claude/settings.json"),
            (FileKind.PERMISSIONS, "ignored", AiToolScope.PROJECT, ".claude/settings.json"),
            (FileKind.RULE, "index", AiToolScope.PROJECT, ".claude/rules/index.md"),
        ],
    )
    def test_the_target_path_of_each_kind_at_each_scope(
        self, kind: FileKind, name: str, scope: AiToolScope, expected: str
    ) -> None:
        assert ClaudeCodeAdapter().target_path(kind, name, scope) == expected

    @pytest.mark.parametrize(
        ("kind", "scope"),
        [
            (FileKind.SKELETON, AiToolScope.PROJECT),
            (FileKind.HOOK, AiToolScope.GLOBAL),
            (FileKind.PERMISSIONS, AiToolScope.GLOBAL),
            (FileKind.RULE, AiToolScope.GLOBAL),
        ],
    )
    def test_a_kind_the_scope_does_not_hold_is_refused(self, kind: FileKind, scope: AiToolScope) -> None:
        with pytest.raises(SEAdapterKindUnsupported):
            ClaudeCodeAdapter().target_path(kind, "name", scope)

    def test_the_ci_kind_is_a_project_kind_and_not_a_global_one(self) -> None:
        assert FileKind.CI in ClaudeCodeAdapter.PROJECT_KINDS
        assert FileKind.CI not in ClaudeCodeAdapter.GLOBAL_KINDS

    def test_the_project_scope_folder_is_the_project_root(self, tmp_path: Path) -> None:
        folder = ClaudeCodeAdapter().scope_folder(AiToolScope.PROJECT, tmp_path / "project", tmp_path / "home")

        assert folder == tmp_path / "project"

    def test_the_global_scope_folder_is_the_claude_folder_of_the_home(self, tmp_path: Path) -> None:
        folder = ClaudeCodeAdapter().scope_folder(AiToolScope.GLOBAL, tmp_path / "project", tmp_path / "home")

        assert folder == tmp_path / "home" / ".claude"

    def test_the_project_file_wins_over_the_global_file_of_the_same_name(self, tmp_path: Path) -> None:
        project, home = tmp_path / "project", tmp_path / "home"
        project_file = self._write(project / ".claude" / "agents" / "reviewer.md")
        self._write(home / ".claude" / "agents" / "reviewer.md")

        assert ClaudeCodeAdapter().file_in_force(FileKind.AGENT, "reviewer", project, home) == project_file

    def test_the_global_file_is_in_force_when_the_project_has_none(self, tmp_path: Path) -> None:
        project, home = tmp_path / "project", tmp_path / "home"
        project.mkdir()
        global_file = self._write(home / ".claude" / "agents" / "reviewer.md")

        assert ClaudeCodeAdapter().file_in_force(FileKind.AGENT, "reviewer", project, home) == global_file

    def test_no_file_is_in_force_when_neither_scope_has_it(self, tmp_path: Path) -> None:
        result: Optional[Path] = ClaudeCodeAdapter().file_in_force(
            FileKind.AGENT, "reviewer", tmp_path / "project", tmp_path / "home"
        )

        assert result is None

    def test_two_different_names_both_resolve(self, tmp_path: Path) -> None:
        project, home = tmp_path / "project", tmp_path / "home"
        planner = self._write(project / ".claude" / "agents" / "planner.md")
        reviewer = self._write(home / ".claude" / "agents" / "reviewer.md")
        adapter = ClaudeCodeAdapter()

        assert adapter.file_in_force(FileKind.AGENT, "planner", project, home) == planner
        assert adapter.file_in_force(FileKind.AGENT, "reviewer", project, home) == reviewer

    @pytest.mark.parametrize("operation", ["scope", "target_path", "files", "scope_folder"])
    def test_an_undeclared_scope_is_refused_and_nothing_is_written(
        self, operation: str, tmp_path: Path, harness_config: HarnessConfig
    ) -> None:
        adapter = ClaudeCodeProjectOnlyAdapter()
        operations = {
            "scope": lambda: adapter.scope(AiToolScope.GLOBAL),
            "target_path": lambda: adapter.target_path(FileKind.AGENT, "reviewer", AiToolScope.GLOBAL),
            "files": lambda: adapter.files(harness_config, AiToolScope.GLOBAL),
            "scope_folder": lambda: adapter.scope_folder(AiToolScope.GLOBAL, tmp_path / "project", tmp_path / "home"),
        }

        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            operations[operation]()

        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert list(tmp_path.iterdir()) == []

    def _write(self, path: Path) -> Path:
        path.parent.mkdir(parents=True)
        path.write_text("content", encoding="utf-8")
        return path
