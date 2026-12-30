from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class TestCodexAdapterScopes:
    def test_the_only_scope_is_the_project_one(self) -> None:
        assert CodexAdapter().scopes() == [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(CodexAdapter.PROJECT_KINDS))
        ]

    @pytest.mark.parametrize(
        ("kind", "name", "expected"),
        [
            (FileKind.INSTRUCTIONS, "ignored", "AGENTS.md"),
            (FileKind.AGENT, "planner", ".codex/agents/planner.toml"),
            (FileKind.SKILL, "board", ".agents/skills/board/SKILL.md"),
            (FileKind.PERMISSIONS, "ignored", ".codex/config.toml"),
            (FileKind.HOOK, "ignored", ".codex/hooks.json"),
            (FileKind.RULE, "hscaffold", ".codex/rules/hscaffold.rules"),
        ],
    )
    def test_the_target_path_of_each_kind_at_the_project_scope(self, kind: FileKind, name: str, expected: str) -> None:
        path = CodexAdapter().target_path(kind, name, AiToolScope.PROJECT)

        assert path == expected
        assert "\\" not in path

    @pytest.mark.parametrize("kind", [FileKind.COMMAND, FileKind.CI, FileKind.SKELETON])
    def test_a_kind_the_project_scope_does_not_hold_is_refused(self, kind: FileKind) -> None:
        with pytest.raises(SEAdapterKindUnsupported):
            CodexAdapter().target_path(kind, "name", AiToolScope.PROJECT)

    @pytest.mark.parametrize("operation", ["scope", "target_path", "files"])
    def test_the_global_scope_is_refused_and_nothing_is_written(
        self, operation: str, tmp_path: Path, harness_config: HarnessConfig
    ) -> None:
        project, home = tmp_path / "project", tmp_path / "home"
        project.mkdir()
        home.mkdir()
        adapter = CodexAdapter()
        operations = {
            "scope": lambda: adapter.scope(AiToolScope.GLOBAL),
            "target_path": lambda: adapter.target_path(FileKind.AGENT, "planner", AiToolScope.GLOBAL),
            "files": lambda: adapter.files(harness_config, AiToolScope.GLOBAL),
        }

        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            operations[operation]()

        assert raised.value.adapter_id == "codex"
        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert list(project.iterdir()) == []
        assert list(home.iterdir()) == []

    def test_the_mcp_config_file_is_key_managed_and_is_a_listed_file(self, harness_config: HarnessConfig) -> None:
        adapter = CodexAdapter()

        key_managed = adapter.key_managed_paths(AiToolScope.PROJECT)

        assert key_managed == [".codex/config.toml"]
        assert set(key_managed) <= {spec.path for spec in adapter.files(harness_config, AiToolScope.PROJECT)}

    def test_the_description_declares_the_project_scope_only(self) -> None:
        assert CodexAdapter().describe().scopes == [AiToolScope.PROJECT]
