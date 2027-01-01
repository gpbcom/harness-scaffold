from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.engine.managed.pack.skill.skill import PackSkillRender
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from tests.engine.managed.pack.helpers import SKILL_BODIES, SKILL_PACKS, a_skill_description

SKILL_ADAPTERS = [ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter, AntigravityAdapter]


class TestPackSkillRender:
    def _render(self, project: Path) -> PackSkillRender:
        return PackSkillRender(PinnedPacks(project))

    def test_the_template_prefix_is_pinned(self) -> None:
        assert PackSkillRender.TEMPLATE_PREFIX == "pack-skill"

    @pytest.mark.parametrize("adapter_class", SKILL_ADAPTERS)
    def test_each_skill_is_a_file_in_the_skills_folder_of_the_tool(
        self, project: Path, adapter_class: Type[AiToolAdapter]
    ) -> None:
        adapter = adapter_class()

        specs = self._render(project).files(adapter, AiToolScope.PROJECT)

        names = [name for names in SKILL_PACKS.values() for name in names]
        assert [spec.path for spec in specs] == [
            adapter.target_path(FileKind.SKILL, name, AiToolScope.PROJECT) for name in names
        ]
        assert {spec.kind for spec in specs} == {FileKind.SKILL}
        assert not any(spec.repository_only for spec in specs)

    def test_the_template_and_its_version_carry_the_pack_version_and_hash(self, project: Path) -> None:
        packs = PinnedPacks(project)

        specs = PackSkillRender(packs).files(ClaudeCodeAdapter(), AiToolScope.PROJECT)

        assert len(specs) == len(packs.skills())
        for spec, (pin, skill) in zip(specs, packs.skills(), strict=True):
            assert spec.template == f"pack-skill/{pin.name}/{skill.name}"
            assert pin.version in spec.template_version
            assert pin.hash in spec.template_version

    def test_a_tool_without_skills_gets_no_file(self, project: Path) -> None:
        assert self._render(project).files(OpenCodeAdapter(), AiToolScope.PROJECT) == []

    def test_a_project_without_packs_gets_no_file(self, tmp_path: Path) -> None:
        assert self._render(tmp_path).files(ClaudeCodeAdapter(), AiToolScope.PROJECT) == []

    def test_the_text_of_a_pack_skill_is_its_skill_file(self, project: Path) -> None:
        render = self._render(project)

        for spec in render.files(ClaudeCodeAdapter(), AiToolScope.PROJECT):
            name = spec.template.rsplit("/", 1)[1]
            text = render.text(spec)

            assert text is not None
            skill = SkillPackFile().parse(name, text)
            assert skill.description == a_skill_description(name)
            assert skill.body.strip() == SKILL_BODIES[name].strip()

    @pytest.mark.parametrize("template", ["skill/board", "agent/planner", "pack-server/.mcp.json"])
    def test_another_spec_has_no_pack_text(self, project: Path, template: str) -> None:
        spec = FileSpec(kind=FileKind.SKILL, path="demo/SKILL.md", template=template, template_version="1")

        assert self._render(project).text(spec) is None
