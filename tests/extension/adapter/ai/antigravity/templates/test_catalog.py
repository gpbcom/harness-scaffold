from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
import hscaffold.extension.adapter.ai.antigravity.antigravity as adapter_module
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool

AGENT_IDS = ["antigravity-agent-planner", "antigravity-agent-implementer"]
SKILL_IDS = [
    "antigravity-skill-hscaffold",
    "antigravity-skill-ticket-plan",
    "antigravity-skill-ticket-run",
    "antigravity-skill-rule-add",
]


class TestTemplateCatalog:
    def _folder(self) -> Path:
        return AppConfigFile().templates_of(Path(adapter_module.__file__))

    def _entries(self) -> List[Dict[str, JsonValue]]:
        data = AppConfigFile().section("adapter", "ai", "antigravity", "templates")
        assert isinstance(data, dict)
        return TypeAdapter(List[Dict[str, JsonValue]]).validate_python(data["templates"])

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "antigravity", "scope": "project"}],
            }
        )

    def _render(self, template_id: str) -> str:
        templates = [
            Template(id=str(entry["id"]), version=str(entry["version"]), path=self._folder() / str(entry["file"]))
            for entry in self._entries()
        ]
        return TemplateRenderer(templates).render(template_id, self._config()).text

    def _front_matter(self, template_id: str) -> Dict[str, JsonValue]:
        lines = self._render(template_id).splitlines()
        assert lines[0] == "---"
        end = lines.index("---", 1)
        return yaml.safe_load("\n".join(lines[1:end]))

    def test_the_catalogue_matches_the_adapter_templates_row_by_row(self) -> None:
        entries = self._entries()
        rows = AntigravityAdapter.TEMPLATES
        assert len(entries) == len(rows) == 11
        for entry, (kind, name, template, repository_only) in zip(entries, rows, strict=True):
            assert entry["id"] == template
            assert entry["version"] == "1"
            assert entry["kind"] == kind.value
            assert entry["name"] == name
            assert entry["repository-only"] is repository_only
            assert entry["scopes"] == (["project"] if repository_only else ["project", "global"])

    def test_every_catalogued_file_exists_below_the_templates_folder(self) -> None:
        for entry in self._entries():
            assert (self._folder() / str(entry["file"])).is_file()

    def test_the_catalogued_files_are_the_eleven_of_the_interface(self) -> None:
        files = [entry["file"] for entry in self._entries()]
        assert files == [
            "AGENTS.md",
            "rules/hscaffold.md",
            "rules.json",
            "agents/planner.md",
            "agents/implementer.md",
            "skills/hscaffold/SKILL.md",
            "skills/ticket-plan/SKILL.md",
            "skills/ticket-run/SKILL.md",
            "skills/rule-add/SKILL.md",
            "hooks.json",
            "mcp-config.json",
        ]

    def test_no_file_name_below_the_templates_folder_holds_an_underscore(self) -> None:
        names = [path.name for path in self._folder().rglob("*") if path.is_file()]
        assert names
        assert [name for name in names if "_" in name] == []

    def test_the_templates_folder_holds_no_python_file(self) -> None:
        assert list(self._folder().rglob("*.py")) == []

    def test_every_template_renders_for_a_minimal_config(self) -> None:
        for entry in self._entries():
            assert self._render(str(entry["id"])).strip()

    @pytest.mark.parametrize("template_id", ["antigravity-instructions", *AGENT_IDS, *SKILL_IDS])
    def test_a_template_that_goes_global_holds_no_placeholder(self, template_id: str) -> None:
        entry = next(entry for entry in self._entries() if entry["id"] == template_id)
        text = (self._folder() / str(entry["file"])).read_text(encoding="utf-8")
        assert "{{" not in text
        assert "{{" not in self._render(template_id)

    def test_the_rules_index_lists_the_hscaffold_rule(self) -> None:
        assert json.loads(self._render("antigravity-rules-index")) == {"rules": ["rules/hscaffold.md"]}

    def test_the_hooks_call_the_guard_and_the_formatter(self) -> None:
        expected = {
            "hooks": {
                "BeforeTool": [{"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard"}]}],
                "AfterTool": [
                    {
                        "matcher": "write_file|replace",
                        "hooks": [{"type": "command", "command": "hscaffold hook format-edited"}],
                    }
                ],
            }
        }
        assert json.loads(self._render("antigravity-hooks")) == expected

    def test_every_hook_command_starts_with_hscaffold_hook(self) -> None:
        data = json.loads(self._render("antigravity-hooks"))
        commands = [hook["command"] for groups in data["hooks"].values() for group in groups for hook in group["hooks"]]
        assert len(commands) == 2
        assert all(command.startswith("hscaffold hook ") for command in commands)

    def test_the_mcp_config_holds_no_server(self) -> None:
        assert json.loads(self._render("antigravity-mcp-config")) == {"mcpServers": {}}

    def test_the_hscaffold_rule_has_no_front_matter(self) -> None:
        text = self._render("antigravity-rule-hscaffold")
        assert text.strip()
        assert not text.startswith("---")

    @pytest.mark.parametrize(
        ("template_id", "tier", "tools"),
        [
            ("antigravity-agent-planner", AgentTier.STRONG, (AgentTool.READ, AgentTool.SEARCH)),
            ("antigravity-agent-implementer", AgentTier.MID, tuple(AgentTool)),
        ],
    )
    def test_an_agent_opens_with_its_name_description_model_and_tools(
        self, template_id: str, tier: AgentTier, tools: Tuple[AgentTool, ...]
    ) -> None:
        front = self._front_matter(template_id)
        assert front["name"] == template_id.removeprefix("antigravity-agent-")
        assert str(front["description"]).strip()
        assert front["model"] == AntigravityAdapter.TIER_MODELS[tier]
        names = [name for tool in tools for name in AntigravityAdapter.TOOL_NAMES[tool]]
        listed = front["tools"]
        items: List[str] = (
            [item.strip() for item in listed.split(",")]
            if isinstance(listed, str)
            else [str(item) for item in listed]
            if isinstance(listed, list)
            else []
        )
        assert sorted(items) == sorted(names)

    @pytest.mark.parametrize("template_id", SKILL_IDS)
    def test_a_skill_opens_with_its_name_and_description(self, template_id: str) -> None:
        front = self._front_matter(template_id)
        assert front["name"] == template_id.removeprefix("antigravity-skill-")
        assert str(front["description"]).strip()

    @pytest.mark.parametrize("template_id", [*AGENT_IDS, *SKILL_IDS])
    def test_an_agent_or_skill_has_a_body_after_its_front_matter(self, template_id: str) -> None:
        lines = self._render(template_id).splitlines()
        end = lines.index("---", 1)
        assert "".join(lines[end + 1 :]).strip()
