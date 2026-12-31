from __future__ import annotations

# Standard library imports
import json
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class TestClaudeCodeAdapterFiles:
    def _agent_names(self) -> List[str]:
        return [kind.value for kind in AgentPackFile().read().kinds]

    def _expected_project(self) -> List[FileSpec]:
        specs = [
            FileSpec(
                kind=FileKind.INSTRUCTIONS,
                path="CLAUDE.md",
                template="claude-code/instructions",
                template_version="1",
                repository_only=True,
            )
        ]
        specs.append(
            FileSpec(
                kind=FileKind.PERMISSIONS,
                path=".claude/settings.json",
                template="claude-code/settings",
                template_version="1",
                repository_only=True,
            )
        )
        specs.append(
            FileSpec(
                kind=FileKind.RULE,
                path=".claude/rules/index.md",
                template="claude-code/rules/index",
                template_version="1",
                repository_only=True,
            )
        )
        specs.append(
            FileSpec(
                kind=FileKind.CI,
                path=".claude/ci/settings.json",
                template="claude-code/ci-settings",
                template_version="1",
                repository_only=True,
            )
        )
        specs.append(
            FileSpec(
                kind=FileKind.PERMISSIONS,
                path=".mcp.json",
                template="claude-code/mcp",
                template_version="1",
                repository_only=True,
            )
        )
        specs += [
            FileSpec(
                kind=FileKind.AGENT,
                path=f".claude/agents/{name}.md",
                template=f"agent/{name}",
                template_version="1",
                repository_only=False,
            )
            for name in self._agent_names()
        ]
        specs += [
            FileSpec(
                kind=FileKind.SKILL,
                path=f".claude/skills/{name}/SKILL.md",
                template=f"skill/{name}",
                template_version="1",
                repository_only=False,
            )
            for name in SkillPackFile().names()
        ]
        return specs + ClaudeCodeAdapter().command_files(AiToolScope.PROJECT)

    def test_the_project_files_are_exactly_those_of_the_interface(self, harness_config: HarnessConfig) -> None:
        assert ClaudeCodeAdapter().files(harness_config, AiToolScope.PROJECT) == self._expected_project()

    def test_the_global_files_end_with_the_command_skills(self, harness_config: HarnessConfig) -> None:
        expected_paths = [f"agents/{name}.md" for name in self._agent_names()] + [
            f"skills/{name}/SKILL.md" for name in SkillPackFile().names()
        ]
        expected_paths += [spec.path for spec in ClaudeCodeAdapter().command_files(AiToolScope.GLOBAL)]
        specs = ClaudeCodeAdapter().files(harness_config, AiToolScope.GLOBAL)
        assert [spec.path for spec in specs] == expected_paths
        assert {spec.kind for spec in specs} == {FileKind.AGENT, FileKind.SKILL}

    def test_no_global_file_belongs_to_one_repository(self, harness_config: HarnessConfig) -> None:
        specs = ClaudeCodeAdapter().files(harness_config, AiToolScope.GLOBAL)
        assert all(not spec.repository_only for spec in specs)
        assert all(spec.kind not in ScopeSpec.REPOSITORY_ONLY_KINDS for spec in specs)

    @pytest.mark.parametrize("path", ["CLAUDE.md", ".claude/settings.json", ".claude/rules/index.md"])
    def test_the_global_scope_lists_no_repository_file(self, harness_config: HarnessConfig, path: str) -> None:
        specs = ClaudeCodeAdapter().files(harness_config, AiToolScope.GLOBAL)
        assert all(not spec.path.endswith(path) for spec in specs)
        assert all(spec.kind not in (FileKind.HOOK, FileKind.CI, FileKind.RULE) for spec in specs)

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_every_file_has_a_template_that_exists(self, harness_config: HarnessConfig, scope: AiToolScope) -> None:
        adapter = ClaudeCodeAdapter()
        by_id = {template.id: template for template in adapter.templates()}
        for spec in adapter.files(harness_config, scope):
            if spec.kind == FileKind.AGENT:
                continue
            assert spec.template in by_id
            assert by_id[spec.template].path.is_file()

    def test_the_own_templates_are_sorted_by_id_and_there_are_twelve(self) -> None:
        adapter = ClaudeCodeAdapter()
        commands = {template.id for template in adapter.command_templates()}
        ids = [template.id for template in adapter.templates() if template.id not in commands]
        assert ids == sorted(ids)
        assert len(ids) == 12

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_every_template_renders_without_error(self, harness_config: HarnessConfig, scope: AiToolScope) -> None:
        adapter = ClaudeCodeAdapter()
        renderer = TemplateRenderer(adapter.templates())
        for spec in adapter.files(harness_config, scope):
            if spec.kind == FileKind.AGENT:
                agent = AgentPackFile().read().agent(AgentKind(spec.template.removeprefix("agent/")))
                assert agent is not None
                assert adapter.render_agent(agent)
            else:
                renderer.render(spec.template, harness_config)

    def test_the_settings_hold_permissions_and_the_catalogue_hooks(self, harness_config: HarnessConfig) -> None:
        adapter = ClaudeCodeAdapter()
        rendered = TemplateRenderer(adapter.templates()).render("claude-code/settings", harness_config)
        settings = json.loads(rendered.text)
        assert isinstance(settings, dict)
        assert "permissions" in settings
        assert "hooks" in settings
        for event, entries in settings["hooks"].items():
            for entry in entries:
                for hook in entry["hooks"]:
                    command = hook["command"]
                    assert command.startswith(ClaudeCodeAdapter.HOOK_COMMAND_PREFIX)
                    name = command[len(ClaudeCodeAdapter.HOOK_COMMAND_PREFIX) :]
                    assert ClaudeCodeAdapter.HOOK_EVENTS[name] == event
        for name, event in ClaudeCodeAdapter.HOOK_EVENTS.items():
            commands = [hook["command"] for entry in settings["hooks"][event] for hook in entry["hooks"]]
            assert ClaudeCodeAdapter.HOOK_COMMAND_PREFIX + name in commands

    def test_the_settings_call_guard_confirm_on_bash_before_a_shell_command(
        self, harness_config: HarnessConfig
    ) -> None:
        adapter = ClaudeCodeAdapter()
        settings = json.loads(TemplateRenderer(adapter.templates()).render("claude-code/settings", harness_config).text)
        assert ClaudeCodeAdapter.HOOK_EVENTS["guard-confirm"] == "PreToolUse"
        entries = [
            entry
            for entry in settings["hooks"]["PreToolUse"]
            if {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10, "onFailure": "block"}
            in entry["hooks"]
        ]
        assert [entry["matcher"] for entry in entries] == ["Bash"]

    def test_the_instructions_name_the_project(self, harness_config: HarnessConfig) -> None:
        adapter = ClaudeCodeAdapter()
        rendered = TemplateRenderer(adapter.templates()).render("claude-code/instructions", harness_config)
        assert "demo" in rendered.text
