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
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool

AGENT_KINDS = [AgentKind.PLANNER, AgentKind.IMPLEMENTER]
SKILL_NAMES = ["hscaffold", "ticket-plan", "ticket-run", "rule-add"]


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

    def _front_matter(self, text: str) -> Dict[str, JsonValue]:
        lines = text.splitlines()
        assert lines[0] == "---"
        end = lines.index("---", 1)
        return yaml.safe_load("\n".join(lines[1:end]))

    def _agent(self, kind: AgentKind) -> str:
        adapter = AntigravityAdapter()
        agent = adapter.agent_pack().agent(kind)
        assert agent is not None
        return adapter.render_agent(agent)

    def _skill(self, name: str) -> str:
        adapter = AntigravityAdapter()
        spec = next(spec for spec in adapter.skill_files(AiToolScope.PROJECT) if spec.template == f"skill/{name}")
        renderer = TemplateRenderer(adapter.skill_templates())
        return adapter.finish_file(spec, renderer.render(spec.template, self._config()).text)

    def test_the_catalogue_matches_the_adapter_templates_row_by_row(self) -> None:
        entries = self._entries()
        rows = AntigravityAdapter.TEMPLATES
        assert len(entries) == len(rows) == 5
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

    def test_the_catalogued_files_are_the_five_of_the_interface(self) -> None:
        files = [entry["file"] for entry in self._entries()]
        assert files == [
            "AGENTS.md",
            "rules/hscaffold.md",
            "rules.json",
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

    @pytest.mark.parametrize("template_id", ["antigravity-instructions"])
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
        ("kind", "tier", "tools"),
        [
            (AgentKind.PLANNER, AgentTier.STRONG, (AgentTool.READ, AgentTool.SEARCH)),
            (AgentKind.IMPLEMENTER, AgentTier.MID, tuple(AgentTool)),
        ],
    )
    def test_an_agent_opens_with_its_name_description_model_and_tools(
        self, kind: AgentKind, tier: AgentTier, tools: Tuple[AgentTool, ...]
    ) -> None:
        front = self._front_matter(self._agent(kind))
        assert front["name"] == kind.value
        assert str(front["description"]).strip()
        assert front["model"] == AntigravityAdapter.TIER_MODELS[tier]
        names = [name for tool in tools for name in AntigravityAdapter.TOOL_NAMES[tool]]
        listed = front["tools"]
        assert isinstance(listed, list)
        assert sorted(str(item) for item in listed) == sorted(names)

    @pytest.mark.parametrize("name", SKILL_NAMES)
    def test_a_skill_opens_with_its_name_and_description(self, name: str) -> None:
        front = self._front_matter(self._skill(name))
        assert front["name"] == name
        assert str(front["description"]).strip()
        assert "side-effects" not in front

    @pytest.mark.parametrize("kind", AGENT_KINDS)
    def test_an_agent_has_a_body_after_its_front_matter(self, kind: AgentKind) -> None:
        lines = self._agent(kind).splitlines()
        end = lines.index("---", 1)
        assert "".join(lines[end + 1 :]).strip()

    @pytest.mark.parametrize("name", SKILL_NAMES)
    def test_a_skill_has_a_body_after_its_front_matter(self, name: str) -> None:
        lines = self._skill(name).splitlines()
        end = lines.index("---", 1)
        assert "".join(lines[end + 1 :]).strip()
