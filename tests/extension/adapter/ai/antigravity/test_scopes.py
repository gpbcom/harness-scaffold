from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class TestAntigravityAdapterScopes:
    PROJECT_KINDS = [
        FileKind.INSTRUCTIONS,
        FileKind.RULE,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.HOOK,
        FileKind.SKELETON,
    ]
    GLOBAL_KINDS = [FileKind.INSTRUCTIONS, FileKind.AGENT, FileKind.SKILL]

    def test_the_scopes_are_the_project_one_and_the_global_one(self) -> None:
        assert AntigravityAdapter().scopes() == [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=self.PROJECT_KINDS),
            ScopeSpec(name=AiToolScope.GLOBAL, root="~/.gemini/config", kinds=self.GLOBAL_KINDS),
        ]

    def test_the_mcp_config_file_is_key_managed_at_the_project_scope_and_is_a_listed_file(
        self, harness_config: HarnessConfig
    ) -> None:
        adapter = AntigravityAdapter()

        key_managed = adapter.key_managed_paths(AiToolScope.PROJECT)

        assert key_managed == [".agents/mcp_config.json"]
        assert set(key_managed) <= {spec.path for spec in adapter.files(harness_config, AiToolScope.PROJECT)}

    def test_no_file_is_key_managed_at_the_global_scope(self) -> None:
        assert AntigravityAdapter().key_managed_paths(AiToolScope.GLOBAL) == []

    def test_the_global_root_is_the_config_folder_not_the_gemini_folder(self) -> None:
        assert AntigravityAdapter().scope(AiToolScope.GLOBAL).root == "~/.gemini/config"

    def test_the_description_names_the_tool_its_scopes_and_its_sorted_capabilities(self) -> None:
        description = AntigravityAdapter().describe()

        assert description.id == "antigravity"
        assert description.name == "Antigravity CLI"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        assert description.capabilities == sorted(AntigravityAdapter.CAPABILITIES, key=lambda item: item.value)
        assert set(description.capabilities) == {
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.AGENTS,
            AdapterCapability.SKILLS,
            AdapterCapability.HOOKS,
            AdapterCapability.HEADLESS,
            AdapterCapability.TIERS,
        }

    @pytest.mark.parametrize(
        ("scope", "kind", "name", "expected"),
        [
            (AiToolScope.PROJECT, FileKind.INSTRUCTIONS, "agents", "AGENTS.md"),
            (AiToolScope.PROJECT, FileKind.RULE, "rules", ".agents/rules.json"),
            (AiToolScope.PROJECT, FileKind.RULE, "hscaffold", ".agents/rules/hscaffold.md"),
            (AiToolScope.PROJECT, FileKind.AGENT, "planner", ".agents/agents/planner.md"),
            (AiToolScope.PROJECT, FileKind.SKILL, "ticket-run", ".agents/skills/ticket-run/SKILL.md"),
            (AiToolScope.PROJECT, FileKind.HOOK, "hooks", ".agents/hooks.json"),
            (AiToolScope.PROJECT, FileKind.SKELETON, "mcp-config", ".agents/mcp_config.json"),
            (AiToolScope.GLOBAL, FileKind.INSTRUCTIONS, "agents", "AGENTS.md"),
            (AiToolScope.GLOBAL, FileKind.AGENT, "implementer", "agents/implementer.md"),
            (AiToolScope.GLOBAL, FileKind.SKILL, "hscaffold", "skills/hscaffold/SKILL.md"),
        ],
    )
    def test_the_target_path_of_each_kind_at_each_scope(
        self, scope: AiToolScope, kind: FileKind, name: str, expected: str
    ) -> None:
        path = AntigravityAdapter().target_path(kind, name, scope)

        assert path == expected
        assert "\\" not in path

    @pytest.mark.parametrize(
        ("scope", "kind"),
        [
            (AiToolScope.PROJECT, FileKind.COMMAND),
            (AiToolScope.PROJECT, FileKind.PERMISSIONS),
            (AiToolScope.PROJECT, FileKind.CI),
            (AiToolScope.GLOBAL, FileKind.COMMAND),
            (AiToolScope.GLOBAL, FileKind.PERMISSIONS),
            (AiToolScope.GLOBAL, FileKind.CI),
            (AiToolScope.GLOBAL, FileKind.RULE),
            (AiToolScope.GLOBAL, FileKind.HOOK),
            (AiToolScope.GLOBAL, FileKind.SKELETON),
        ],
    )
    def test_a_kind_a_scope_does_not_hold_is_refused(self, scope: AiToolScope, kind: FileKind) -> None:
        with pytest.raises(SEAdapterKindUnsupported) as raised:
            AntigravityAdapter().target_path(kind, "name", scope)

        assert raised.value.adapter_id == "antigravity"

    @pytest.mark.parametrize("operation", ["scope", "target_path", "files"])
    def test_a_scope_the_adapter_no_longer_declares_is_refused_and_nothing_is_written(
        self,
        operation: str,
        tmp_path: Path,
        harness_config: HarnessConfig,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        adapter = AntigravityAdapter()
        project_spec = adapter.scopes()[0]
        monkeypatch.setattr(adapter, "scopes", lambda: [project_spec])
        operations = {
            "scope": lambda: adapter.scope(AiToolScope.GLOBAL),
            "target_path": lambda: adapter.target_path(FileKind.AGENT, "planner", AiToolScope.GLOBAL),
            "files": lambda: adapter.files(harness_config, AiToolScope.GLOBAL),
        }

        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            operations[operation]()

        assert raised.value.adapter_id == "antigravity"
        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert list(tmp_path.iterdir()) == []
