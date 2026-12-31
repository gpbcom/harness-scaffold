from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestNeutralSkillPack:
    SIDE_EFFECT_COMMANDS = {
        "board-release",
        "board-publish",
        "tickets-approve",
        "board-create",
        "board-prune",
        "board-babysit",
        "board-schedule",
    }

    def _adapter(self, adapter_id: str) -> AiToolAdapter:
        return Registry().get(RegistryKind.AI_TOOL, adapter_id)()

    def _renderings(self, adapter_id: str, root: Path) -> List[Tuple[AiToolScope, ManagedFile, str]]:
        found: List[Tuple[AiToolScope, ManagedFile, str]] = []
        for spec in self._adapter(adapter_id).scopes():
            if FileKind.SKILL not in spec.kinds and FileKind.COMMAND not in spec.kinds:
                continue
            data: Dict[str, JsonValue] = {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": adapter_id, "scope": spec.name.value}],
            }
            config = HarnessConfigFile().validate(data)
            scope_root = root / spec.name.value
            scope_root.mkdir()
            files, _ = ScopeRender(scope_root, spec.name).render(config)
            found.extend((spec.name, managed, content.decode("utf-8")) for managed, content in files)
        return found

    def _skills_and_commands(self, adapter_id: str, root: Path) -> List[Tuple[AiToolScope, ManagedFile, str]]:
        adapter = self._adapter(adapter_id)
        pack = {f"skill/{name}" for name in SkillPackFile().names()}
        return [
            (scope, managed, text)
            for scope, managed, text in self._renderings(adapter_id, root)
            if managed.template in pack | {spec.template for spec in adapter.command_files(scope)}
        ]

    def _folder_name(self, path: str) -> str:
        file = Path(path)
        return file.parent.name if file.name == "SKILL.md" else file.stem

    def _side_effect_names(self) -> Set[str]:
        commands = HarnessCommandCatalogFile().read().commands
        return {skill.name for skill in SkillPackFile().read() if skill.side_effects} | {
            command.name for command in commands if command.side_effects
        }

    def _front_matter(self, text: str) -> Dict[str, JsonValue]:
        lines = text.splitlines()
        assert lines[0] == "---", "The file has no front matter."
        data: Dict[str, JsonValue] = yaml.safe_load("\n".join(lines[1 : lines.index("---", 1)]))
        return data

    def _description_fault(self, description: str, maximum: Optional[int]) -> Optional[str]:
        sentences = re.split(r"(?<=[.!?])\s+", description.strip())
        if sentences[0].startswith("Use when"):
            return "it does not first state what it does"
        if not any(sentence.startswith("Use when ") for sentence in sentences[1:]):
            return "it has no sentence starting 'Use when'"
        if maximum is not None and len(description) > maximum:
            return f"it is longer than {maximum} characters"
        return None

    @pytest.mark.parametrize(
        ("description", "maximum", "fault"),
        [
            ("Release a version.", None, "it has no sentence starting 'Use when'"),
            ("Release a version, use when asked.", None, "it has no sentence starting 'Use when'"),
            ("Use when the person asks for a release.", None, "it does not first state what it does"),
            ("Release a version. Use when asked for one.", 10, "it is longer than 10 characters"),
            ("Release a version. Use when asked for one.", 1536, None),
            ("Release a version. Use when asked for one.", None, None),
        ],
    )
    def test_the_description_check_tells_a_description_without_use_when(
        self, description: str, maximum: Optional[int], fault: Optional[str]
    ) -> None:
        assert self._description_fault(description, maximum) == fault

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_every_skill_of_the_pack_is_rendered_from_the_neutral_template(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        if AdapterCapability.SKILLS not in self._adapter(adapter_id).CAPABILITIES:
            pytest.skip(f"The {adapter_id} adapter has no skills.")
        names = SkillPackFile().names()

        renderings = self._renderings(adapter_id, tmp_path)

        scopes = {scope for scope, managed, _ in renderings if managed.kind.value == FileKind.SKILL.value}
        assert names
        assert scopes
        for scope in scopes:
            found = {
                (self._folder_name(managed.path), managed.template)
                for found_scope, managed, _ in renderings
                if found_scope is scope and managed.template.startswith("skill/")
            }
            assert found == {(name, f"skill/{name}") for name in names}

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_no_adapter_holds_a_skill_template_of_its_own_tool(self, adapter_id: str) -> None:
        root = AppConfigFile().templates("adapter", "ai")

        held = [
            template.id
            for template in self._adapter(adapter_id).templates()
            if template.path.is_relative_to(root) and "skills" in template.path.relative_to(root).parts
        ]

        assert held == []

    def test_the_templates_folder_of_the_adapters_holds_no_skill(self) -> None:
        root = AppConfigFile().templates("adapter", "ai")

        held = [
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and "skills" in path.relative_to(root).parts
        ]

        assert held == []

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_every_skill_and_command_description_says_when_to_use_it(self, tmp_path: Path, adapter_id: str) -> None:
        maximum = self._adapter(adapter_id).SKILL_DESCRIPTION_MAX

        renderings = self._skills_and_commands(adapter_id, tmp_path)

        assert renderings
        faults = [
            f"{managed.path} at the {scope.value} scope: {fault}"
            for scope, managed, text in renderings
            if (fault := self._description_fault(str(self._front_matter(text)["description"]), maximum))
        ]
        assert faults == []

    def test_every_harness_command_says_whether_it_has_side_effects(self) -> None:
        section = AppConfigFile().section("harness-commands")

        assert isinstance(section, list)
        assert [
            entry["name"]
            for entry in section
            if isinstance(entry, dict) and not isinstance(entry.get("side-effects"), bool)
        ] == []

    def test_the_commands_with_side_effects_are_the_release_publish_approve_and_board_writes(self) -> None:
        commands = HarnessCommandCatalogFile().read().commands

        assert {command.name for command in commands if command.side_effects} == self.SIDE_EFFECT_COMMANDS

    def test_claude_code_leaves_each_side_effect_skill_to_the_person(self, tmp_path: Path) -> None:
        renderings = self._skills_and_commands(ClaudeCodeAdapter.ID, tmp_path)
        side_effects = self._side_effect_names()

        expected = {
            (scope, managed.path) for scope, managed, _ in renderings if self._folder_name(managed.path) in side_effects
        }
        held = {
            (scope, managed.path)
            for scope, managed, text in renderings
            if self._front_matter(text).get("disable-model-invocation") is True
        }

        assert {self._folder_name(path) for _, path in expected} >= self.SIDE_EFFECT_COMMANDS
        assert held == expected

    def test_codex_leaves_each_side_effect_skill_to_the_person(self, tmp_path: Path) -> None:
        renderings = self._renderings(CodexAdapter.ID, tmp_path)
        side_effects = self._side_effect_names()

        expected = {
            (scope, f"{Path(managed.path).parent.as_posix()}/agents/openai.yaml")
            for scope, managed, _ in renderings
            if Path(managed.path).name == "SKILL.md" and self._folder_name(managed.path) in side_effects
        }
        policies = {
            (scope, managed.path): yaml.safe_load(text)
            for scope, managed, text in renderings
            if managed.path.endswith("/agents/openai.yaml")
        }

        assert {Path(path).parent.parent.name for _, path in expected} >= self.SIDE_EFFECT_COMMANDS
        assert set(policies) == expected
        assert list(policies.values()) == [{"policy": {"allow_implicit_invocation": False}}] * len(expected)

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_a_tool_with_no_invocation_setting_reports_the_lack(self, adapter_id: str) -> None:
        adapter = self._adapter(adapter_id)
        if AdapterCapability.SKILLS not in adapter.CAPABILITIES and adapter.command_form() is None:
            pytest.skip(f"The {adapter_id} adapter has no skills and no commands.")
        has_setting = adapter_id in {ClaudeCodeAdapter.ID, CodexAdapter.ID}

        lacking = [lack for lack in adapter.lacks() if lack.capability is AdapterCapability.SKILL_INVOCATION]

        assert (AdapterCapability.SKILL_INVOCATION in adapter.CAPABILITIES) is has_setting
        assert len(lacking) == (0 if has_setting else 1)

    @pytest.mark.parametrize("name", ["ticket-plan", "ticket-run"])
    def test_claude_code_has_the_ticket_skills(self, tmp_path: Path, name: str) -> None:
        renderings = self._renderings(ClaudeCodeAdapter.ID, tmp_path)

        paths = {managed.path for scope, managed, _ in renderings if scope is AiToolScope.PROJECT}

        assert f".claude/skills/{name}/SKILL.md" in paths
