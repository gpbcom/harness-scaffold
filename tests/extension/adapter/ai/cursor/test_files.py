from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec


class TestCursorAdapterFiles:
    ROWS: List[Tuple[FileKind, str, str, bool]] = [
        (FileKind.INSTRUCTIONS, "AGENTS.md", "cursor-instructions", False),
        (FileKind.RULE, ".cursor/rules/hscaffold.mdc", "cursor-rule-hscaffold", True),
        (FileKind.RULE, ".grok/rules/hscaffold.md", "grok-rule-hscaffold", True),
        (FileKind.AGENT, ".cursor/agents/planner.md", "cursor-agent-planner", False),
        (FileKind.AGENT, ".cursor/agents/implementer.md", "cursor-agent-implementer", False),
        (FileKind.SKILL, ".cursor/skills/hscaffold/SKILL.md", "cursor-skill-hscaffold", False),
        (FileKind.SKILL, ".grok/skills/hscaffold/SKILL.md", "grok-skill-hscaffold", False),
        (FileKind.SKILL, ".cursor/skills/interview/SKILL.md", "cursor-skill-interview", False),
        (FileKind.SKILL, ".grok/skills/interview/SKILL.md", "grok-skill-interview", False),
        (FileKind.SKILL, ".cursor/skills/rule-add/SKILL.md", "cursor-skill-rule-add", False),
        (FileKind.SKILL, ".grok/skills/rule-add/SKILL.md", "grok-skill-rule-add", False),
        (FileKind.COMMAND, ".cursor/commands/ticket-plan.md", "cursor-command-ticket-plan", False),
        (FileKind.COMMAND, ".cursor/commands/ticket-run.md", "cursor-command-ticket-run", False),
        (FileKind.HOOK, ".cursor/hooks.json", "cursor-hooks", True),
        (FileKind.HOOK, ".grok/hooks/hscaffold.json", "grok-hooks", True),
        (FileKind.PERMISSIONS, ".cursor/mcp.json", "cursor-mcp", True),
        (FileKind.PERMISSIONS, ".grok/config.toml", "grok-config", True),
    ]

    def _expected(self) -> List[FileSpec]:
        return [
            FileSpec(kind=kind, path=path, template=template, template_version="1", repository_only=repository_only)
            for kind, path, template, repository_only in self.ROWS
        ] + CursorAdapter().command_files(AiToolScope.PROJECT)

    def test_the_files_and_command_skills_are_listed_in_order(self, harness_config: HarnessConfig) -> None:
        assert CursorAdapter().files(harness_config, AiToolScope.PROJECT) == self._expected()

    @pytest.mark.parametrize(
        "path",
        [
            "AGENTS.md",
            ".cursor/rules/hscaffold.mdc",
            ".cursor/agents/planner.md",
            ".cursor/skills/hscaffold/SKILL.md",
            ".cursor/commands/ticket-plan.md",
            ".cursor/hooks.json",
            ".cursor/mcp.json",
            ".grok/rules/hscaffold.md",
            ".grok/skills/hscaffold/SKILL.md",
            ".cursor/skills/interview/SKILL.md",
            ".grok/skills/interview/SKILL.md",
            ".cursor/skills/rule-add/SKILL.md",
            ".grok/skills/rule-add/SKILL.md",
            ".grok/hooks/hscaffold.json",
            ".grok/config.toml",
        ],
    )
    def test_every_surface_of_the_tool_is_listed(self, harness_config: HarnessConfig, path: str) -> None:
        paths = [spec.path for spec in CursorAdapter().files(harness_config, AiToolScope.PROJECT)]

        assert path in paths

    def test_the_config_is_not_read(self, harness_config: HarnessConfig) -> None:
        other = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "cursor", "scope": "project"}],
            }
        )

        assert CursorAdapter().files(other, AiToolScope.PROJECT) == CursorAdapter().files(
            harness_config, AiToolScope.PROJECT
        )

    def test_the_global_scope_is_refused_and_nothing_is_written(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        with pytest.raises(SEAdapterScopeUnsupported) as raised:
            CursorAdapter().files(harness_config, AiToolScope.GLOBAL)

        assert raised.value.adapter_id == "cursor"
        assert "global" in str(raised.value)
        assert "project" in str(raised.value)
        assert list(tmp_path.iterdir()) == []

    def test_a_missing_executable_still_lists_every_file(
        self, harness_config: HarnessConfig, missing_executable: str
    ) -> None:
        adapter = CursorAdapter(executable=missing_executable)

        assert adapter.files(harness_config, AiToolScope.PROJECT) == self._expected()
