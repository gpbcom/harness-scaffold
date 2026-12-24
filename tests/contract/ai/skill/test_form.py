from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported


class TestForm:
    ADAPTERS: ClassVar[List[Type[AiToolAdapter]]] = [
        ClaudeCodeAdapter,
        CodexAdapter,
        GeminiAdapter,
        CursorAdapter,
        AntigravityAdapter,
        AgentsMdAdapter,
    ]
    COPIES: ClassVar[Dict[Type[AiToolAdapter], Tuple[Tuple[str, str], ...]]] = {
        ClaudeCodeAdapter: (("", ".claude/skills"),),
        CodexAdapter: (("", ".agents/skills"),),
        GeminiAdapter: (("", ".gemini/skills"),),
        CursorAdapter: (("cursor-", ".cursor/skills"), ("grok-", ".grok/skills")),
        AntigravityAdapter: (("", ".agents/skills"),),
        AgentsMdAdapter: (("", ".agents/skills"),),
    }
    EXISTING: ClassVar[Dict[Type[AiToolAdapter], List[Tuple[FileKind, str, str]]]] = {
        ClaudeCodeAdapter: [
            (FileKind.SKILL, f".claude/skills/{name}/SKILL.md", f"claude-code/skills/{name}")
            for name in ("board", "interview", "release", "rule-add")
        ],
        CodexAdapter: [
            (FileKind.SKILL, f".agents/skills/{name}/SKILL.md", f"codex-skill-{name}")
            for name in ("board", "interview", "release", "rule-add")
        ],
        GeminiAdapter: [
            (FileKind.SKILL, ".gemini/skills/hscaffold/SKILL.md", "gemini-skill-hscaffold"),
            (FileKind.SKILL, ".gemini/skills/interview/SKILL.md", "gemini-skill-interview"),
            (FileKind.SKILL, ".gemini/skills/rule-add/SKILL.md", "gemini-skill-rule-add"),
            (FileKind.COMMAND, ".gemini/commands/ticket-plan.toml", "gemini-command-ticket-plan"),
            (FileKind.COMMAND, ".gemini/commands/ticket-run.toml", "gemini-command-ticket-run"),
        ],
        CursorAdapter: [
            (FileKind.SKILL, ".cursor/skills/hscaffold/SKILL.md", "cursor-skill-hscaffold"),
            (FileKind.SKILL, ".grok/skills/hscaffold/SKILL.md", "grok-skill-hscaffold"),
            (FileKind.SKILL, ".cursor/skills/interview/SKILL.md", "cursor-skill-interview"),
            (FileKind.SKILL, ".grok/skills/interview/SKILL.md", "grok-skill-interview"),
            (FileKind.SKILL, ".cursor/skills/rule-add/SKILL.md", "cursor-skill-rule-add"),
            (FileKind.SKILL, ".grok/skills/rule-add/SKILL.md", "grok-skill-rule-add"),
            (FileKind.COMMAND, ".cursor/commands/ticket-plan.md", "cursor-command-ticket-plan"),
            (FileKind.COMMAND, ".cursor/commands/ticket-run.md", "cursor-command-ticket-run"),
        ],
        AntigravityAdapter: [
            (FileKind.SKILL, f".agents/skills/{name}/SKILL.md", f"antigravity-skill-{name}")
            for name in ("hscaffold", "ticket-plan", "ticket-run", "rule-add")
        ],
        AgentsMdAdapter: [
            (FileKind.SKILL, f".agents/skills/{name}/SKILL.md", f"agents-md-skill-{name}")
            for name in ("hscaffold", "board", "interview", "release", "ticket-plan", "ticket-run")
        ],
    }

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_the_command_form_of_a_shipped_adapter_is_the_skill(self, adapter_type: Type[AiToolAdapter]) -> None:
        assert adapter_type().command_form() is FileKind.SKILL

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_every_person_command_has_each_of_its_copies_as_a_skill(self, adapter_type: Type[AiToolAdapter]) -> None:
        adapter = adapter_type()
        commands = adapter.commands().person_commands()
        expected = [
            (FileKind.SKILL, f"{folder}/{command.name}/SKILL.md", f"{adapter.ID}-command-{prefix}{command.name}")
            for command in commands
            for prefix, folder in self.COPIES[adapter_type]
        ]

        found = adapter.command_files(AiToolScope.PROJECT)

        assert commands
        assert [(spec.kind, spec.path, spec.template) for spec in found] == expected
        assert {spec.template_version for spec in found} == {adapter.TEMPLATE_VERSION}
        assert not any(spec.repository_only for spec in found)

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_the_files_of_an_adapter_end_with_its_command_files_and_no_path_comes_twice(
        self, adapter_type: Type[AiToolAdapter], harness_config: HarnessConfig
    ) -> None:
        adapter = adapter_type()

        files = adapter.files(harness_config, AiToolScope.PROJECT)
        commands = adapter.command_files(AiToolScope.PROJECT)
        paths = [spec.path for spec in files]

        assert commands
        assert files[-len(commands) :] == commands
        assert len(paths) == len(set(paths))

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_the_command_paths_are_those_of_the_command_files_at_each_scope(
        self, adapter_type: Type[AiToolAdapter]
    ) -> None:
        adapter = adapter_type()

        for scope in adapter.scopes():
            files = adapter.command_files(scope.name)
            for command in adapter.commands().person_commands():
                templates = [f"{adapter.ID}-command-{prefix}{command.name}" for prefix, _ in self.COPIES[adapter_type]]
                expected = [spec.path for spec in files if spec.template in templates]

                assert len(expected) == len(templates)
                assert adapter.command_paths(command, scope.name) == expected

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_a_command_outside_the_catalogue_still_has_its_paths(self, adapter_type: Type[AiToolAdapter]) -> None:
        adapter = adapter_type()
        unlisted = adapter.commands().person_commands()[0].model_copy(update={"name": "unlisted-command"})

        found = adapter.command_paths(unlisted, AiToolScope.PROJECT)

        assert found == [f"{folder}/unlisted-command/SKILL.md" for _, folder in self.COPIES[adapter_type]]

    def test_the_command_files_of_an_undeclared_scope_are_refused(self) -> None:
        with pytest.raises(SEAdapterScopeUnsupported):
            AgentsMdAdapter().command_files(AiToolScope.GLOBAL)

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_the_skills_that_already_exist_are_still_listed_unchanged(
        self, adapter_type: Type[AiToolAdapter], harness_config: HarnessConfig
    ) -> None:
        files = adapter_type().files(harness_config, AiToolScope.PROJECT)
        listed = [(spec.kind, spec.path, spec.template) for spec in files]

        assert [row for row in self.EXISTING[adapter_type] if row not in listed] == []
