from __future__ import annotations

# Standard library imports
import logging
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.description.description import AdapterDescription
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class TestCursorAdapterScopes:
    ROWS: List[Tuple[FileKind, str, str]] = [
        (FileKind.INSTRUCTIONS, "agents", "AGENTS.md"),
        (FileKind.RULE, "cursor-hscaffold", ".cursor/rules/hscaffold.mdc"),
        (FileKind.RULE, "grok-hscaffold", ".grok/rules/hscaffold.md"),
        (FileKind.AGENT, "planner", ".cursor/agents/planner.md"),
        (FileKind.AGENT, "implementer", ".cursor/agents/implementer.md"),
        (FileKind.SKILL, "cursor-hscaffold", ".cursor/skills/hscaffold/SKILL.md"),
        (FileKind.SKILL, "grok-hscaffold", ".grok/skills/hscaffold/SKILL.md"),
        (FileKind.COMMAND, "ticket-plan", ".cursor/commands/ticket-plan.md"),
        (FileKind.COMMAND, "ticket-run", ".cursor/commands/ticket-run.md"),
        (FileKind.HOOK, "cursor-hooks", ".cursor/hooks.json"),
        (FileKind.HOOK, "grok-hooks", ".grok/hooks/hscaffold.json"),
        (FileKind.PERMISSIONS, "cursor-mcp", ".cursor/mcp.json"),
        (FileKind.PERMISSIONS, "grok-config", ".grok/config.toml"),
    ]

    def test_the_only_scope_is_the_project_one(self) -> None:
        assert CursorAdapter().scopes() == [
            ScopeSpec(
                name=AiToolScope.PROJECT,
                root=".",
                kinds=[
                    FileKind.INSTRUCTIONS,
                    FileKind.RULE,
                    FileKind.AGENT,
                    FileKind.SKILL,
                    FileKind.COMMAND,
                    FileKind.HOOK,
                    FileKind.PERMISSIONS,
                ],
            )
        ]

    def test_both_mcp_config_files_are_key_managed_and_are_listed_files(self, harness_config: HarnessConfig) -> None:
        adapter = CursorAdapter()

        key_managed = adapter.key_managed_paths(AiToolScope.PROJECT)

        assert key_managed == [".cursor/mcp.json", ".grok/config.toml"]
        assert set(key_managed) <= {spec.path for spec in adapter.files(harness_config, AiToolScope.PROJECT)}

    def test_the_description_names_cursor_and_its_seven_capabilities(self) -> None:
        capabilities = sorted(
            [
                AdapterCapability.INSTRUCTIONS,
                AdapterCapability.AGENTS,
                AdapterCapability.SKILLS,
                AdapterCapability.COMMANDS,
                AdapterCapability.HOOKS,
                AdapterCapability.PERMISSIONS,
                AdapterCapability.HEADLESS,
            ],
            key=lambda capability: capability.value,
        )

        assert CursorAdapter().describe() == AdapterDescription(
            id="cursor", name="Cursor", scopes=[AiToolScope.PROJECT], capabilities=capabilities
        )

    def test_the_global_scope_is_refused_naming_both_scopes_and_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterScopeUnsupported) as raised:
            CursorAdapter().scope(AiToolScope.GLOBAL)

        assert raised.value.adapter_id == "cursor"
        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize("kind", list(FileKind))
    def test_the_target_path_at_the_global_scope_is_refused_for_every_kind(self, kind: FileKind) -> None:
        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            CursorAdapter().target_path(kind, "sample", AiToolScope.GLOBAL)

        assert raised.value.adapter_id == "cursor"

    @pytest.mark.parametrize(("kind", "name", "expected"), ROWS)
    def test_the_target_path_of_each_template_row(self, kind: FileKind, name: str, expected: str) -> None:
        assert CursorAdapter().target_path(kind, name, AiToolScope.PROJECT) == expected

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            (FileKind.INSTRUCTIONS, "AGENTS.md"),
            (FileKind.RULE, ".cursor/rules/sample.mdc"),
            (FileKind.AGENT, ".cursor/agents/sample.md"),
            (FileKind.SKILL, ".cursor/skills/sample/SKILL.md"),
            (FileKind.COMMAND, ".cursor/commands/sample.md"),
            (FileKind.HOOK, ".cursor/hooks.json"),
            (FileKind.PERMISSIONS, ".grok/config.toml"),
        ],
    )
    def test_the_fallback_path_of_a_name_without_a_row(self, kind: FileKind, expected: str) -> None:
        assert CursorAdapter().target_path(kind, "sample", AiToolScope.PROJECT) == expected

    @pytest.mark.parametrize("kind", [FileKind.CI, FileKind.SKELETON])
    def test_a_kind_the_project_scope_does_not_hold_is_refused(self, kind: FileKind) -> None:
        with pytest.raises(SEAdapterKindUnsupported) as raised:
            CursorAdapter().target_path(kind, "sample", AiToolScope.PROJECT)

        assert raised.value.adapter_id == "cursor"

    @pytest.mark.parametrize(
        "kind",
        [
            FileKind.INSTRUCTIONS,
            FileKind.RULE,
            FileKind.AGENT,
            FileKind.SKILL,
            FileKind.COMMAND,
            FileKind.HOOK,
            FileKind.PERMISSIONS,
        ],
    )
    def test_every_path_is_relative_with_forward_slashes(self, kind: FileKind) -> None:
        path = CursorAdapter().target_path(kind, "sample", AiToolScope.PROJECT)

        assert "\\" not in path
        assert ".." not in path.split("/")
        assert not path.startswith(("/", "~"))
