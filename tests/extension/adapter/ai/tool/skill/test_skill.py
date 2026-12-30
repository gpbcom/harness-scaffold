from __future__ import annotations

# Standard library imports
from typing import FrozenSet, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from tests.extension.adapter.ai.tool.agent.pack_ai_tool import PackAiTool


class TestSkill:
    def _spec(self, template: str, kind: FileKind = FileKind.SKILL) -> FileSpec:
        return FileSpec(kind=kind, path="skill/name.md", template=template, template_version="1")

    def _text(self, extra: str, body: str = "Body.\n") -> str:
        return f"---\nname: release\ndescription: Releases. Use when asked.\n{extra}---\n\n{body}"

    def _invocation_lacks(self, adapter: PackAiTool) -> List[Lack]:
        return [lack for lack in adapter.lacks() if lack.capability == AdapterCapability.SKILL_INVOCATION]

    def test_one_skill_file_is_listed_per_skill_of_the_pack(self) -> None:
        files = PackAiTool().skill_files(AiToolScope.PROJECT)

        assert files == [
            FileSpec(kind=FileKind.SKILL, path=f"skill/{name}.md", template=f"skill/{name}", template_version="1")
            for name in ("interview", "release")
        ]

    def test_every_copy_of_a_skill_shares_the_template_of_the_skill(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "_skill_copies", lambda adapter, name: [name, f"{name}-copy"])

        files = PackAiTool().skill_files(AiToolScope.PROJECT)

        assert [(spec.path, spec.template) for spec in files] == [
            ("skill/interview.md", "skill/interview"),
            ("skill/interview-copy.md", "skill/interview"),
            ("skill/release.md", "skill/release"),
            ("skill/release-copy.md", "skill/release"),
        ]

    @pytest.mark.parametrize(
        ("capabilities", "kinds"),
        [
            (frozenset(AdapterCapability) - {AdapterCapability.SKILLS}, (FileKind.SKILL, FileKind.COMMAND)),
            (frozenset(AdapterCapability), (FileKind.INSTRUCTIONS,)),
        ],
    )
    def test_no_skill_file_is_listed_without_the_capability_or_the_kind(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capabilities: FrozenSet[AdapterCapability],
        kinds: Tuple[FileKind, ...],
    ) -> None:
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", capabilities)
        monkeypatch.setattr(PackAiTool, "PROJECT_KINDS", kinds)

        assert PackAiTool().skill_files(AiToolScope.PROJECT) == []

    def test_one_template_is_listed_per_skill_of_the_pack(self) -> None:
        assert PackAiTool().skill_templates() == [
            Template(id=f"skill/{name}", version="1", path=SkillPackFile().path(name))
            for name in ("interview", "release")
        ]

    def test_an_adapter_without_skills_lists_no_skill_template(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", frozenset(AdapterCapability) - {AdapterCapability.SKILLS})

        assert PackAiTool().skill_templates() == []

    def test_the_templates_are_the_command_templates_then_the_skill_templates(self) -> None:
        adapter = PackAiTool()

        assert [template.id for template in adapter.templates()] == [
            "pack-tool-command-tickets-run",
            "pack-tool-command-board-show",
            "skill/interview",
            "skill/release",
        ]

    @pytest.mark.parametrize(
        ("template", "expected"),
        [
            ("skill/release", True),
            ("skill/interview", False),
            ("pack-tool-command-tickets-run", True),
            ("pack-tool-command-board-show", False),
            ("agent/planner", False),
            ("pack-tool-instructions", False),
        ],
    )
    def test_the_side_effects_of_a_file_are_those_of_its_skill_or_command(self, template: str, expected: bool) -> None:
        assert PackAiTool().side_effects(self._spec(template)) is expected

    def test_a_copy_of_a_command_has_the_side_effects_of_the_command(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "_command_names", lambda adapter, command: [f"{command.name}-copy"])

        assert PackAiTool().side_effects(self._spec("pack-tool-command-tickets-run-copy")) is True

    @pytest.mark.parametrize(
        ("kind", "template"),
        [(FileKind.SKILL, "skill/release"), (FileKind.COMMAND, "pack-tool-command-tickets-run")],
    )
    def test_a_file_with_side_effects_is_left_for_the_person_to_start(self, kind: FileKind, template: str) -> None:
        text = PackAiTool().finish_file(self._spec(template, kind), self._text("side-effects: true\n"))

        assert text == self._text("disable-model-invocation: true\n")

    def test_the_setting_comes_from_the_skill_even_without_a_side_effects_line(self) -> None:
        text = PackAiTool().finish_file(self._spec("skill/release"), self._text(""))

        assert text == self._text("disable-model-invocation: true\n")

    def test_a_file_without_side_effects_only_loses_the_side_effects_line(self) -> None:
        text = PackAiTool().finish_file(self._spec("skill/interview"), self._text("side-effects: false\n"))

        assert text == self._text("")

    def test_a_tool_without_the_setting_only_drops_the_side_effects_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "INVOCATION_SETTING", None)

        text = PackAiTool().finish_file(self._spec("skill/release"), self._text("side-effects: true\n"))

        assert text == self._text("")

    def test_a_side_effects_line_of_the_body_is_kept(self) -> None:
        body = "side-effects: none here.\n"

        text = PackAiTool().finish_file(self._spec("skill/interview"), self._text("", body))

        assert text == self._text("", body)

    def test_a_file_that_is_no_skill_or_command_is_unchanged(self) -> None:
        text = self._text("side-effects: true\n")

        assert PackAiTool().finish_file(self._spec("skill/release", FileKind.AGENT), text) == text

    @pytest.mark.parametrize(
        ("missing", "kinds"),
        [
            (frozenset(), (FileKind.SKILL, FileKind.COMMAND)),
            (frozenset({AdapterCapability.SKILLS}), (FileKind.COMMAND,)),
            (frozenset(), (FileKind.INSTRUCTIONS,)),
        ],
    )
    def test_a_tool_that_runs_skills_or_commands_without_the_setting_reports_the_lack(
        self,
        monkeypatch: pytest.MonkeyPatch,
        missing: FrozenSet[AdapterCapability],
        kinds: Tuple[FileKind, ...],
    ) -> None:
        capabilities = frozenset(AdapterCapability) - {AdapterCapability.SKILL_INVOCATION} - missing
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", capabilities)
        monkeypatch.setattr(PackAiTool, "PROJECT_KINDS", kinds)
        replacement, message = PackAiTool.INVOCATION_LACK

        lacks = self._invocation_lacks(PackAiTool())

        assert lacks == [
            Lack(
                capability=AdapterCapability.SKILL_INVOCATION,
                replacement=replacement,
                message=message.format(name="Pack Tool"),
            )
        ]
        assert "Pack Tool" in lacks[0].message

    def test_a_tool_with_neither_skills_nor_commands_has_no_invocation_lack(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        missing = {AdapterCapability.SKILL_INVOCATION, AdapterCapability.SKILLS, AdapterCapability.COMMANDS}
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", frozenset(AdapterCapability) - missing)

        assert self._invocation_lacks(PackAiTool()) == []

    def test_a_tool_with_the_setting_has_no_invocation_lack(self) -> None:
        assert self._invocation_lacks(PackAiTool()) == []

    def test_an_invocation_lack_row_of_the_adapter_is_not_doubled(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            PackAiTool, "CAPABILITIES", frozenset(AdapterCapability) - {AdapterCapability.SKILL_INVOCATION}
        )
        row = (AdapterCapability.SKILL_INVOCATION, "Its own replacement.", "Its own message.")
        monkeypatch.setattr(PackAiTool, "LACKS", (row,))

        assert self._invocation_lacks(PackAiTool()) == [Lack(capability=row[0], replacement=row[1], message=row[2])]
