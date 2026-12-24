from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.ai.cursor import cursor
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig


class TestCursorTemplatesCatalog:
    FILES: ClassVar[Dict[str, str]] = {
        "cursor-instructions": "AGENTS.md",
        "cursor-rule-hscaffold": "cursor/rules/hscaffold.mdc",
        "grok-rule-hscaffold": "grok/rules/hscaffold.md",
        "cursor-agent-planner": "cursor/agents/planner.md",
        "cursor-agent-implementer": "cursor/agents/implementer.md",
        "cursor-skill-hscaffold": "cursor/skills/hscaffold/SKILL.md",
        "grok-skill-hscaffold": "grok/skills/hscaffold/SKILL.md",
        "cursor-skill-interview": "cursor/skills/interview/SKILL.md",
        "grok-skill-interview": "grok/skills/interview/SKILL.md",
        "cursor-skill-rule-add": "cursor/skills/rule-add/SKILL.md",
        "grok-skill-rule-add": "grok/skills/rule-add/SKILL.md",
        "cursor-command-ticket-plan": "cursor/commands/ticket-plan.md",
        "cursor-command-ticket-run": "cursor/commands/ticket-run.md",
        "cursor-hooks": "cursor/hooks.json",
        "grok-hooks": "grok/hooks/hscaffold.json",
        "cursor-mcp": "cursor/mcp.json",
        "grok-config": "grok/config.toml",
    }

    def _folder(self) -> Path:
        return AppConfigFile().templates_of(Path(cursor.__file__))

    def _entries(self) -> List[Dict[str, JsonValue]]:
        data = AppConfigFile().section("adapter", "ai", "cursor", "templates")
        assert isinstance(data, dict)
        assert list(data) == ["templates"]
        return TypeAdapter(List[Dict[str, JsonValue]]).validate_python(data["templates"])

    def test_the_catalogue_lists_the_17_templates_in_order(self) -> None:
        entries = self._entries()
        assert len(entries) == 17
        assert [entry["id"] for entry in entries] == [row[2] for row in CursorAdapter.TEMPLATES]

    @pytest.mark.parametrize("index", range(17))
    def test_an_entry_equals_its_row_of_the_adapter(self, index: int) -> None:
        kind, name, template_id, repository_only = CursorAdapter.TEMPLATES[index]
        entry = self._entries()[index]
        assert entry["id"] == template_id
        assert entry["kind"] == kind.value
        assert entry["name"] == name
        assert entry["repository-only"] is repository_only

    @pytest.mark.parametrize("index", range(17))
    def test_an_entry_has_its_version_scope_and_file(self, index: int) -> None:
        entry = self._entries()[index]
        assert entry["version"] == "1"
        assert entry["scopes"] == ["project"]
        assert entry["file"] == self.FILES[str(entry["id"])]

    @pytest.mark.parametrize("index", range(17))
    def test_every_file_of_the_catalogue_exists(self, index: int) -> None:
        entry = self._entries()[index]
        assert (self._folder() / str(entry["file"])).is_file()

    def test_the_ids_are_unique(self) -> None:
        ids = [entry["id"] for entry in self._entries()]
        assert len(set(ids)) == len(ids)

    def test_the_ids_are_the_templates_of_the_project_files(self, harness_config: HarnessConfig) -> None:
        adapter = CursorAdapter()
        commands = adapter.command_files(AiToolScope.PROJECT)
        specs = [spec for spec in adapter.files(harness_config, AiToolScope.PROJECT) if spec not in commands]
        assert [entry["id"] for entry in self._entries()] == [spec.template for spec in specs]
