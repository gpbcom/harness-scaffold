from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue, TypeAdapter

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.gemini import gemini
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool


class TestTemplateCatalog:
    FOLDER = AppConfigFile().templates_of(Path(gemini.__file__))

    def _entries(self) -> List[Dict[str, JsonValue]]:
        data = AppConfigFile().section("adapter", "ai", "gemini", "templates")
        assert isinstance(data, dict)
        return TypeAdapter(List[Dict[str, JsonValue]]).validate_python(data["templates"])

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

    def _templates(self) -> List[Template]:
        return [
            Template(id=str(entry["id"]), version=str(entry["version"]), path=self.FOLDER / str(entry["file"]))
            for entry in self._entries()
        ]

    def _render(self, template_id: str) -> str:
        return TemplateRenderer(self._templates()).render(template_id, self._config()).text

    def _agent_front_matter(self, kind: AgentKind) -> Dict[str, JsonValue]:
        adapter = GeminiAdapter()
        agent = adapter.agent_pack().agent(kind)
        assert agent is not None
        text = adapter.render_agent(agent)
        assert text.startswith("---\n")
        return yaml.safe_load(text.split("---\n", 2)[1])

    def _skill_front_matter(self, name: str) -> Dict[str, JsonValue]:
        adapter = GeminiAdapter()
        spec = next(spec for spec in adapter.skill_files(AiToolScope.PROJECT) if spec.template == f"skill/{name}")
        renderer = TemplateRenderer(adapter.skill_templates())
        text = adapter.finish_file(spec, renderer.render(spec.template, self._config()).text)
        assert text.startswith("---\n")
        return yaml.safe_load(text.split("---\n", 2)[1])

    def test_the_catalog_has_one_entry_per_template_row(self) -> None:
        rows = [
            (kind.value, name, template_id, repository_only)
            for kind, name, template_id, repository_only in GeminiAdapter.TEMPLATES
        ]
        found = [(e["kind"], e["name"], e["id"], e["repository-only"]) for e in self._entries()]
        assert found == rows

    def test_every_entry_has_the_template_version(self) -> None:
        assert all(str(e["version"]) == GeminiAdapter.TEMPLATE_VERSION for e in self._entries())

    def test_global_is_a_scope_only_of_the_global_kinds_that_are_not_repository_only(self) -> None:
        global_kinds = {kind.value for kind in GeminiAdapter.GLOBAL_KINDS}
        for entry in self._entries():
            expected = entry["kind"] in global_kinds and not entry["repository-only"]
            scopes = entry["scopes"]
            assert isinstance(scopes, list)
            assert ("global" in scopes) is expected

    def test_every_file_the_catalog_names_exists(self) -> None:
        assert all((self.FOLDER / str(e["file"])).is_file() for e in self._entries())

    def test_every_template_renders_with_a_minimal_configuration(self) -> None:
        renderer = TemplateRenderer(self._templates())
        for template in self._templates():
            try:
                assert renderer.render(template.id, self._config()).text
            except SETemplateVariableMissing as error:
                pytest.fail(f"{template.id} needs a variable: {error}")

    def test_the_settings_hold_tools_hooks_and_servers(self) -> None:
        settings = json.loads(self._render("gemini-settings"))
        assert isinstance(settings, dict)
        assert {"tools", "hooks", "mcpServers"} <= set(settings)
        assert isinstance(settings["mcpServers"], dict)

    def test_the_settings_exclude_every_forbidden_action(self) -> None:
        excluded = json.loads(self._render("gemini-settings"))["tools"]["exclude"]
        for action in GeminiAdapter.FORBIDDEN_ACTIONS:
            assert f"run_shell_command({action})" in excluded

    def test_every_hook_command_is_an_hscaffold_hook_and_the_guard_is_there(self) -> None:
        commands: List[str] = []

        def walk(node: JsonValue) -> None:
            if isinstance(node, dict):
                command = node.get("command")
                if isinstance(command, str):
                    commands.append(command)
                for child in node.values():
                    walk(child)
            elif isinstance(node, list):
                for child in node:
                    walk(child)

        walk(json.loads(self._render("gemini-settings"))["hooks"])
        assert commands
        assert all(command.startswith("hscaffold hook ") for command in commands)
        assert "hscaffold hook guard" not in commands

    def test_the_hooks_are_wired_with_their_matchers_and_tool_option(self) -> None:
        hooks = json.loads(self._render("gemini-settings"))["hooks"]

        def pairs(event: str) -> List[Tuple[str, str]]:
            return [(entry["matcher"], hook["command"]) for entry in hooks[event] for hook in entry["hooks"]]

        assert pairs("BeforeTool") == [
            ("run_shell_command", "hscaffold hook guard-git --tool gemini"),
            ("run_shell_command", "hscaffold hook guard-confirm --tool gemini"),
            ("write_file|replace", "hscaffold hook guard-ownership --tool gemini"),
        ]
        assert pairs("AfterTool") == [("write_file|replace", "hscaffold hook format-edited --tool gemini")]

    def test_the_settings_call_guard_confirm_on_the_shell_tool_before_it_runs(self) -> None:
        hooks = json.loads(self._render("gemini-settings"))["hooks"]
        shell = [entry for entry in hooks["BeforeTool"] if entry["matcher"] == "run_shell_command"]
        commands = [hook["command"] for entry in shell for hook in entry["hooks"]]
        assert "hscaffold hook guard-confirm --tool gemini" in commands

    @pytest.mark.parametrize(
        ("kind", "tier"),
        [(AgentKind.PLANNER, AgentTier.STRONG), (AgentKind.IMPLEMENTER, AgentTier.MID)],
    )
    def test_an_agent_has_its_name_description_model_and_tools(self, kind: AgentKind, tier: AgentTier) -> None:
        meta = self._agent_front_matter(kind)
        assert meta["name"] == kind.value
        assert isinstance(meta["description"], str)
        assert meta["description"]
        assert meta["model"] == GeminiAdapter().model_for_tier(tier)
        known = {name for names in GeminiAdapter.TOOL_NAMES.values() for name in names}
        tools = meta["tools"]
        assert isinstance(tools, list)
        assert tools
        assert set(tools) <= known

    def test_the_planner_gets_only_the_read_and_search_tools(self) -> None:
        allowed = set(GeminiAdapter.TOOL_NAMES[AgentTool.READ]) | set(GeminiAdapter.TOOL_NAMES[AgentTool.SEARCH])
        tools = self._agent_front_matter(AgentKind.PLANNER)["tools"]
        assert isinstance(tools, list)
        assert set(tools) <= allowed

    @pytest.mark.parametrize("name", ["hscaffold", "interview", "rule-add"])
    def test_a_skill_of_the_pack_keeps_its_name(self, name: str) -> None:
        front = self._skill_front_matter(name)
        assert front["name"] == name
        assert "side-effects" not in front

    @pytest.mark.parametrize("template_id", ["gemini-command-ticket-plan", "gemini-command-ticket-run"])
    def test_a_command_parses_as_toml_with_a_description_and_a_prompt(self, template_id: str) -> None:
        data = tomllib.loads(self._render(template_id))
        assert isinstance(data["description"], str)
        assert isinstance(data["prompt"], str)
