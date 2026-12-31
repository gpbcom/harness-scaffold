from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class TestGeminiAdapterScopes:
    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "gemini", "scope": "project"}],
            }
        )

    def test_the_scopes_are_the_project_one_then_the_global_one(self) -> None:
        assert GeminiAdapter().scopes() == [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(GeminiAdapter.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root="~/.gemini", kinds=list(GeminiAdapter.GLOBAL_KINDS)),
        ]

    def test_the_description_names_the_tool_its_scopes_and_its_capabilities(self) -> None:
        description = GeminiAdapter().describe()

        assert description.id == "gemini"
        assert description.name == "Gemini CLI"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        assert description.capabilities == sorted(
            (
                capability
                for capability in AdapterCapability
                if capability
                not in {
                    AdapterCapability.STRUCTURED_OUTPUT,
                    AdapterCapability.REASONING_LEVELS,
                    AdapterCapability.TURN_LIMIT,
                    AdapterCapability.SKILL_INVOCATION,
                    AdapterCapability.RATE_LIMIT_ANSWER,
                    AdapterCapability.PLUGIN_BUNDLE,
                    AdapterCapability.MCP_CLIENT,
                    AdapterCapability.NOTIFY,
                    AdapterCapability.SCHEDULED_RUN,
                    AdapterCapability.CONVERSATION,
                }
            ),
            key=lambda capability: capability.value,
        )

    @pytest.mark.parametrize(
        ("kind", "name", "scope", "expected"),
        [
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.PROJECT, "GEMINI.md"),
            (FileKind.AGENT, "planner", AiToolScope.PROJECT, ".gemini/agents/planner.md"),
            (FileKind.SKILL, "board", AiToolScope.PROJECT, ".gemini/skills/board/SKILL.md"),
            (FileKind.COMMAND, "ticket-plan", AiToolScope.PROJECT, ".gemini/commands/ticket-plan.toml"),
            (FileKind.HOOK, "ignored", AiToolScope.PROJECT, ".gemini/settings.json"),
            (FileKind.PERMISSIONS, "ignored", AiToolScope.PROJECT, ".gemini/settings.json"),
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.GLOBAL, "GEMINI.md"),
            (FileKind.AGENT, "planner", AiToolScope.GLOBAL, "agents/planner.md"),
            (FileKind.SKILL, "board", AiToolScope.GLOBAL, "skills/board/SKILL.md"),
            (FileKind.COMMAND, "ticket-plan", AiToolScope.GLOBAL, "commands/ticket-plan.toml"),
        ],
    )
    def test_the_target_path_of_each_kind_at_each_scope(
        self, kind: FileKind, name: str, scope: AiToolScope, expected: str
    ) -> None:
        path = GeminiAdapter().target_path(kind, name, scope)

        assert path == expected
        assert "\\" not in path

    @pytest.mark.parametrize(
        ("scope", "kind"),
        [
            (AiToolScope.PROJECT, FileKind.RULE),
            (AiToolScope.PROJECT, FileKind.CI),
            (AiToolScope.PROJECT, FileKind.SKELETON),
            (AiToolScope.GLOBAL, FileKind.HOOK),
            (AiToolScope.GLOBAL, FileKind.PERMISSIONS),
            (AiToolScope.GLOBAL, FileKind.RULE),
            (AiToolScope.GLOBAL, FileKind.CI),
            (AiToolScope.GLOBAL, FileKind.SKELETON),
        ],
    )
    def test_a_kind_the_scope_does_not_hold_is_refused(self, scope: AiToolScope, kind: FileKind) -> None:
        with pytest.raises(SEAdapterKindUnsupported) as raised:
            GeminiAdapter().target_path(kind, "name", scope)

        assert raised.value.adapter_id == "gemini"

    @pytest.mark.parametrize("kind", [FileKind.SKILL, FileKind.AGENT, FileKind.COMMAND])
    def test_the_project_file_of_a_name_wins_over_the_global_one_of_the_same_name(self, kind: FileKind) -> None:
        adapter = GeminiAdapter()

        project = adapter.target_path(kind, "review", AiToolScope.PROJECT)
        global_path = adapter.target_path(kind, "review", AiToolScope.GLOBAL)

        assert project == ".gemini/" + global_path
        assert GeminiAdapter.SCOPE_PRECEDENCE[0] == AiToolScope.PROJECT

    @pytest.mark.parametrize("operation", ["scope", "target_path", "files"])
    def test_a_scope_the_adapter_does_not_declare_is_refused_and_nothing_is_written(
        self, operation: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter = GeminiAdapter()
        project_spec = adapter.scopes()[0]
        monkeypatch.setattr(adapter, "scopes", lambda: [project_spec])
        operations = {
            "scope": lambda: adapter.scope(AiToolScope.GLOBAL),
            "target_path": lambda: adapter.target_path(FileKind.AGENT, "planner", AiToolScope.GLOBAL),
            "files": lambda: adapter.files(self._config(), AiToolScope.GLOBAL),
        }

        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            operations[operation]()

        assert raised.value.adapter_id == "gemini"
        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert list(tmp_path.iterdir()) == []
