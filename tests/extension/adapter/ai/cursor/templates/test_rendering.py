from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.cursor import cursor
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestCursorTemplatesRendering:
    HOOKS: ClassVar[Dict[str, JsonValue]] = {
        "version": 1,
        "hooks": {
            "beforeShellExecution": [
                {"command": "hscaffold hook guard-git --tool cursor", "failClosed": True},
                {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": True},
            ],
            "afterFileEdit": [{"command": "hscaffold hook format-edited --tool cursor"}],
            "stop": [{"command": "hscaffold hook check-touched --tool cursor"}],
        },
    }

    def _folder(self) -> Path:
        return AppConfigFile().templates_of(Path(cursor.__file__))

    def _entries(self) -> List[Dict[str, JsonValue]]:
        data = AppConfigFile().section("adapter", "ai", "cursor", "templates")
        return TypeAdapter(Dict[str, List[Dict[str, JsonValue]]]).validate_python(data)["templates"]

    def _renderer(self) -> TemplateRenderer:
        templates = [
            Template(id=str(entry["id"]), version="1", path=self._folder() / str(entry["file"]))
            for entry in self._entries()
        ]
        return TemplateRenderer(templates)

    def _render(self, template_id: str, config: HarnessConfig) -> str:
        return self._renderer().render(template_id, config).text

    def _front_matter(self, text: str) -> Tuple[Dict[str, JsonValue], str]:
        lines = text.split("\n")
        assert lines[0] == "---"
        end = lines.index("---", 1)
        return yaml.safe_load("\n".join(lines[1:end])), "\n".join(lines[end + 1 :])

    @pytest.mark.parametrize("index", range(9))
    def test_every_template_renders(self, index: int, harness_config: HarnessConfig) -> None:
        template_id = CursorAdapter.TEMPLATES[index][2]
        assert self._render(template_id, harness_config).strip()

    def test_the_instructions_name_the_project_and_no_other_template_has_a_placeholder(
        self, harness_config: HarnessConfig
    ) -> None:
        text = self._render("cursor-instructions", harness_config)
        assert text.startswith("# ")
        assert "demo" in text
        for entry in self._entries():
            if entry["id"] != "cursor-instructions":
                assert "{{" not in (self._folder() / str(entry["file"])).read_text(encoding="utf-8")

    def test_the_rule_front_matter_holds_a_description_and_always_apply(self, harness_config: HarnessConfig) -> None:
        meta, body = self._front_matter(self._render("cursor-rule-hscaffold", harness_config))
        assert isinstance(meta["description"], str)
        assert meta["description"].strip()
        assert meta["alwaysApply"] is True
        assert body.strip()

    @pytest.mark.parametrize(("name", "readonly"), [("planner", True), ("implementer", False)])
    def test_an_agent_front_matter_holds_its_name_and_readonly_flag(self, name: str, readonly: bool) -> None:
        adapter = CursorAdapter()
        agent = adapter.agent_pack().agent(AgentKind(name))
        assert agent is not None
        meta, body = self._front_matter(adapter.render_agent(agent))
        assert meta["name"] == name
        assert isinstance(meta["description"], str)
        assert meta["description"].strip()
        assert meta["readonly"] is readonly
        assert "tools" not in meta
        assert "model" not in meta
        assert body.strip()

    @pytest.mark.parametrize("name", SkillPackFile().names())
    def test_a_skill_front_matter_holds_its_name_and_description(
        self, name: str, harness_config: HarnessConfig
    ) -> None:
        adapter = CursorAdapter()
        renderer = TemplateRenderer(adapter.skill_templates())
        specs = [spec for spec in adapter.skill_files(AiToolScope.PROJECT) if spec.template == f"skill/{name}"]

        assert [spec.path for spec in specs] == [f".cursor/skills/{name}/SKILL.md", f".grok/skills/{name}/SKILL.md"]
        for spec in specs:
            text = adapter.finish_file(spec, renderer.render(spec.template, harness_config).text)
            meta, body = self._front_matter(text)
            assert meta["name"] == name
            assert isinstance(meta["description"], str)
            assert meta["description"].strip()
            assert "side-effects" not in meta
            assert "disable-model-invocation" not in meta
            assert body.strip()

    @pytest.mark.parametrize(
        "template_id",
        ["grok-rule-hscaffold", "cursor-command-ticket-plan", "cursor-command-ticket-run"],
    )
    def test_a_command_and_the_grok_rule_start_with_a_title(
        self, template_id: str, harness_config: HarnessConfig
    ) -> None:
        text = self._render(template_id, harness_config)
        assert text.startswith("# ")
        assert text.split("\n", 1)[1].strip()

    @pytest.mark.parametrize("template_id", ["cursor-hooks", "grok-hooks"])
    def test_the_hooks_files_are_the_pinned_object_with_guards_that_fail_closed(
        self, template_id: str, harness_config: HarnessConfig
    ) -> None:
        data = json.loads(self._render(template_id, harness_config))
        assert data == self.HOOKS
        for hooks in data["hooks"].values():
            for hook in hooks:
                assert hook["command"].startswith("hscaffold hook ")
                if hook["command"].startswith("hscaffold hook guard-"):
                    assert hook["failClosed"] is True

    @pytest.mark.parametrize("template_id", ["cursor-hooks", "grok-hooks"])
    def test_the_hooks_call_guard_confirm_before_a_shell_execution_and_fail_closed(
        self, template_id: str, harness_config: HarnessConfig
    ) -> None:
        data = json.loads(self._render(template_id, harness_config))
        assert {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": True} in data["hooks"][
            "beforeShellExecution"
        ]

    def test_the_mcp_file_declares_no_server(self, harness_config: HarnessConfig) -> None:
        assert json.loads(self._render("cursor-mcp", harness_config)) == {"mcpServers": {}}

    def test_the_grok_config_denies_the_forbidden_actions(self, harness_config: HarnessConfig) -> None:
        data = tomllib.loads(self._render("grok-config", harness_config))
        assert data == {"permission": {"deny": list(CursorAdapter.FORBIDDEN_ACTIONS)}, "mcp_servers": {}}
