from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec


class TestGeminiAdapterFiles:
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

    def _spec(self, kind: FileKind, path: str, template: str, repository_only: bool = False) -> FileSpec:
        return FileSpec(
            kind=kind,
            path=path,
            template=template,
            template_version="1",
            repository_only=repository_only,
        )

    def _project(self) -> List[FileSpec]:
        return [
            self._spec(FileKind.INSTRUCTIONS, "GEMINI.md", "gemini-instructions"),
            self._spec(FileKind.PERMISSIONS, ".gemini/settings.json", "gemini-settings", True),
            self._spec(FileKind.AGENT, ".gemini/agents/planner.md", "gemini-agent-planner"),
            self._spec(FileKind.AGENT, ".gemini/agents/implementer.md", "gemini-agent-implementer"),
            self._spec(FileKind.SKILL, ".gemini/skills/hscaffold/SKILL.md", "gemini-skill-hscaffold"),
            self._spec(FileKind.SKILL, ".gemini/skills/interview/SKILL.md", "gemini-skill-interview"),
            self._spec(FileKind.SKILL, ".gemini/skills/rule-add/SKILL.md", "gemini-skill-rule-add"),
            self._spec(FileKind.COMMAND, ".gemini/commands/ticket-plan.toml", "gemini-command-ticket-plan"),
            self._spec(FileKind.COMMAND, ".gemini/commands/ticket-run.toml", "gemini-command-ticket-run"),
        ]

    def _global(self) -> List[FileSpec]:
        return [
            self._spec(FileKind.INSTRUCTIONS, "GEMINI.md", "gemini-instructions"),
            self._spec(FileKind.AGENT, "agents/planner.md", "gemini-agent-planner"),
            self._spec(FileKind.AGENT, "agents/implementer.md", "gemini-agent-implementer"),
            self._spec(FileKind.SKILL, "skills/hscaffold/SKILL.md", "gemini-skill-hscaffold"),
            self._spec(FileKind.SKILL, "skills/interview/SKILL.md", "gemini-skill-interview"),
            self._spec(FileKind.SKILL, "skills/rule-add/SKILL.md", "gemini-skill-rule-add"),
            self._spec(FileKind.COMMAND, "commands/ticket-plan.toml", "gemini-command-ticket-plan"),
            self._spec(FileKind.COMMAND, "commands/ticket-run.toml", "gemini-command-ticket-run"),
        ]

    def test_the_project_files_are_the_nine_of_the_interface_then_the_command_skills(self) -> None:
        specs = GeminiAdapter().files(self._config(), AiToolScope.PROJECT)
        commands = GeminiAdapter().command_files(AiToolScope.PROJECT)

        assert len(specs) == 9 + len(commands)
        assert specs == self._project() + commands

    def test_only_the_settings_file_belongs_to_one_repository(self) -> None:
        specs = GeminiAdapter().files(self._config(), AiToolScope.PROJECT)

        assert [spec.path for spec in specs if spec.repository_only] == [".gemini/settings.json"]

    def test_the_global_files_are_the_eight_of_the_interface_then_the_command_skills(self) -> None:
        specs = GeminiAdapter().files(self._config(), AiToolScope.GLOBAL)
        commands = GeminiAdapter().command_files(AiToolScope.GLOBAL)

        assert len(specs) == 8 + len(commands)
        assert specs == self._global() + commands

    def test_the_global_files_hold_nothing_of_one_repository(self) -> None:
        specs = GeminiAdapter().files(self._config(), AiToolScope.GLOBAL)

        assert not any(spec.repository_only for spec in specs)
        assert not any(spec.path.endswith("settings.json") for spec in specs)
        assert not any(spec.kind in (FileKind.HOOK, FileKind.PERMISSIONS) for spec in specs)

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_the_files_do_not_depend_on_the_config(self, scope: AiToolScope, harness_config: HarnessConfig) -> None:
        adapter = GeminiAdapter()

        assert adapter.files(harness_config, scope) == adapter.files(self._config(), scope)
