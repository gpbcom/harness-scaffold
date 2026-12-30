from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestCodexAdapterFiles:
    VERBS = ("commit", "merge", "rebase", "stash", "reset", "push")
    POLICY_TEMPLATE = "codex-skill-policy"

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "codex", "scope": "project"}],
            }
        )

    def _expected(self) -> List[FileSpec]:
        specs = [
            FileSpec(
                kind=FileKind.INSTRUCTIONS,
                path="AGENTS.md",
                template="codex-instructions",
                template_version="1",
                repository_only=False,
            )
        ]
        specs += [
            FileSpec(
                kind=FileKind.PERMISSIONS,
                path=".codex/config.toml",
                template="codex-config",
                template_version="1",
                repository_only=False,
            ),
            FileSpec(
                kind=FileKind.HOOK,
                path=".codex/hooks.json",
                template="codex-hooks",
                template_version="1",
                repository_only=True,
            ),
            FileSpec(
                kind=FileKind.RULE,
                path=".codex/rules/hscaffold.rules",
                template="codex-rules",
                template_version="1",
                repository_only=True,
            ),
        ]
        specs += [
            FileSpec(
                kind=FileKind.AGENT,
                path=f".codex/agents/{kind.value}.toml",
                template=f"agent/{kind.value}",
                template_version="1",
                repository_only=False,
            )
            for kind in AgentPackFile().read().kinds
        ]
        specs += [
            FileSpec(
                kind=FileKind.SKILL,
                path=f".agents/skills/{name}/SKILL.md",
                template=f"skill/{name}",
                template_version="1",
                repository_only=False,
            )
            for name in SkillPackFile().names()
        ]
        return specs + CodexAdapter().command_files(AiToolScope.PROJECT)

    def _without_policies(self, specs: List[FileSpec]) -> List[FileSpec]:
        return [spec for spec in specs if spec.template != self.POLICY_TEMPLATE]

    def _render_agent(self, kind: AgentKind) -> str:
        agent = AgentPackFile().read().agent(kind)
        assert agent is not None
        return CodexAdapter().render_agent(agent)

    def _render(self, template: str) -> str:
        return TemplateRenderer(CodexAdapter().templates()).render(template, self._config()).text

    def _install(self, tmp_path: Path) -> Tuple[Path, Manifest, List[FileSpec]]:
        config = self._config()
        adapter = CodexAdapter()
        renderer = TemplateRenderer(adapter.templates())
        specs = adapter.files(config, AiToolScope.PROJECT)
        batch = []
        for spec in specs:
            managed = ManagedFile(
                path=spec.path,
                tool="codex",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            if spec.kind == FileKind.AGENT:
                text = self._render_agent(AgentKind(spec.template.removeprefix("agent/")))
            else:
                text = renderer.render(spec.template, config).text
            batch.append((managed, text.encode("utf-8")))
        project = tmp_path / "project"
        project.mkdir()
        manifest = Generation(project, AiToolScope.PROJECT, "0.1.0").generate(batch)
        return project, manifest, specs

    def test_the_project_files_are_its_own_then_the_agents_skills_and_command_skills(self) -> None:
        specs = CodexAdapter().files(self._config(), AiToolScope.PROJECT)
        assert self._without_policies(specs) == self._expected()

    def test_each_side_effect_skill_and_command_skill_has_one_policy_file(self) -> None:
        adapter = CodexAdapter()
        specs = adapter.files(self._config(), AiToolScope.PROJECT)
        policies = [spec for spec in specs if spec.template == self.POLICY_TEMPLATE]
        names = {skill.name for skill in SkillPackFile().read() if skill.side_effects}
        names |= {command.name for command in adapter.commands().person_commands() if command.side_effects}

        assert names
        assert sorted(spec.path for spec in policies) == sorted(
            f".agents/skills/{name}/agents/openai.yaml" for name in names
        )
        assert {spec.kind for spec in policies} == {FileKind.SKILL}

    def test_only_the_hook_and_the_rule_belong_to_one_repository(self) -> None:
        specs = CodexAdapter().files(self._config(), AiToolScope.PROJECT)
        assert {spec.kind for spec in specs if spec.repository_only} == {FileKind.HOOK, FileKind.RULE}

    def test_every_surface_of_codex_is_among_the_paths(self) -> None:
        paths = [spec.path for spec in CodexAdapter().files(self._config(), AiToolScope.PROJECT)]
        expected = ["AGENTS.md", ".codex/config.toml", ".codex/hooks.json", ".codex/rules/hscaffold.rules"]
        expected += [f".codex/agents/{kind.value}.toml" for kind in AgentPackFile().read().kinds]
        expected += [f".agents/skills/{name}/SKILL.md" for name in SkillPackFile().names()]
        assert set(expected) <= set(paths)
        assert len(set(paths)) == len(paths)

    def test_the_templates_match_the_files_one_for_one(self) -> None:
        adapter = CodexAdapter()
        templates = adapter.templates()
        specs = adapter.files(self._config(), AiToolScope.PROJECT)
        ids = [template.id for template in templates]
        assert len(ids) == len(set(ids))
        assert set(ids) == {spec.template for spec in specs if spec.kind != FileKind.AGENT}
        assert all(template.version == "1" for template in templates)

    def test_every_template_path_is_a_file_under_the_templates_folder(self) -> None:
        root = Path(__file__).resolve().parents[5] / "src" / "hscaffold" / "conf" / "templates" / "adapter" / "ai"
        folders = {root / "codex", root / "command", root.parents[1] / "skill"}
        for template in CodexAdapter().templates():
            assert template.path.is_file()
            assert folders & set(template.path.resolve().parents)

    def test_the_instructions_hold_the_project_name(self) -> None:
        assert "demo" in self._render("codex-instructions")

    def test_each_agent_is_toml_with_its_name_model_description_and_instructions(self) -> None:
        adapter = CodexAdapter()
        pack = AgentPackFile().read()
        for agent in pack.agents:
            data = tomllib.loads(self._render_agent(agent.kind))
            assert data["name"] == agent.kind.value
            assert data["model"] == adapter.model_for_tier(agent.tier)
            assert data["description"] == agent.description
            assert data["developer_instructions"] == adapter.agent_body(agent)

    def test_each_skill_opens_with_a_front_matter_of_its_name_and_description(self) -> None:
        for name in SkillPackFile().names():
            text = self._render(f"skill/{name}")
            assert text.startswith("---")
            front = text.split("---")[1].splitlines()
            assert f"name: {name}" in front
            assert any(line.startswith("description:") for line in front)

    def test_the_config_is_toml_with_its_policy_sandbox_and_mcp_table(self) -> None:
        data = tomllib.loads(self._render("codex-config"))
        assert data["approval_policy"] == "on-request"
        assert data["sandbox_mode"] == "workspace-write"
        assert isinstance(data["mcp_servers"], dict)

    def test_the_hooks_are_a_json_object_calling_the_guard_and_the_formatter(self) -> None:
        text = self._render("codex-hooks")
        data = json.loads(text)
        assert isinstance(data, dict)
        assert data == {
            "hooks": {
                "PreToolUse": [
                    {"command": "hscaffold hook guard-git --tool codex"},
                    {"command": "hscaffold hook guard-confirm --tool codex"},
                ],
                "PostToolUse": [{"command": "hscaffold hook format-edited --tool codex"}],
            }
        }
        assert "hscaffold hook guard " not in text

    def test_the_hooks_call_guard_confirm_before_each_tool_use(self) -> None:
        data = json.loads(self._render("codex-hooks"))
        assert {"command": "hscaffold hook guard-confirm --tool codex"} in data["hooks"]["PreToolUse"]

    @pytest.mark.parametrize("verb", VERBS)
    def test_the_rules_forbid_each_git_verb(self, verb: str) -> None:
        lines = self._render("codex-rules").splitlines()
        assert f'prefix_rule(pattern = ["git", "{verb}"], decision = "forbidden")' in lines

    def test_the_installation_writes_every_file_and_lists_it_in_the_manifest(self, tmp_path: Path) -> None:
        project, manifest, specs = self._install(tmp_path)
        for spec in specs:
            assert (project / spec.path).is_file()
            assert manifest.is_managed(spec.path)

    def test_the_manifest_file_is_written_in_the_project_folder(self, tmp_path: Path) -> None:
        project, _manifest, _specs = self._install(tmp_path)
        assert ManifestFile().location(project).is_file()

    def test_the_installation_writes_nothing_outside_the_project_folder(self, tmp_path: Path) -> None:
        self._install(tmp_path)
        assert [path.name for path in tmp_path.iterdir()] == ["project"]
