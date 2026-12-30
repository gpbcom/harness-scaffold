from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.skill.exception import SESkillPackInvalid, SESkillPackUnreadable
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.model.core.skill.definition.definition import SkillDefinition


class TestSkillPackFile:
    DESCRIPTION: ClassVar[str] = "Shows the board. Use when the person asks for the board."
    LOGGER_NAME: ClassVar[str] = "hscaffold.core.skill.pack.pack"
    SHIPPED: ClassVar[List[str]] = [
        "board",
        "hscaffold",
        "interview",
        "release",
        "rule-add",
        "ticket-plan",
        "ticket-run",
    ]

    def _app(self, tmp_path: Path) -> AppConfigFile:
        path = tmp_path / "app.yaml"
        path.write_text("comment-styles: {}\n", encoding="utf-8")
        return AppConfigFile(path)

    def _text(self, name: str, body: str = "Show the board.", **changes: JsonValue) -> str:
        front: Dict[str, JsonValue] = {"name": name, "description": self.DESCRIPTION}
        front.update(changes)
        return f"---\n{yaml.safe_dump(front, sort_keys=False)}---\n{body}\n"

    def _skill(self, tmp_path: Path, folder: str, text: str) -> Path:
        path = tmp_path / "templates" / "skill" / folder / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_places_of_the_pack_are_named(self) -> None:
        assert SkillPackFile.OWNER == ("skill",)
        assert SkillPackFile.FILE_NAME == "SKILL.md"

    def test_the_folder_and_the_path_of_a_skill_are_in_the_skill_templates(self, tmp_path: Path) -> None:
        reader = SkillPackFile(self._app(tmp_path))

        assert reader.folder() == tmp_path / "templates" / "skill"
        assert reader.path("board") == tmp_path / "templates" / "skill" / "board" / "SKILL.md"

    def test_the_names_are_the_sorted_folders_that_hold_a_skill(self, tmp_path: Path) -> None:
        self._skill(tmp_path, "release", self._text("release"))
        self._skill(tmp_path, "board", self._text("board"))
        (tmp_path / "templates" / "skill" / "empty").mkdir()
        (tmp_path / "templates" / "skill" / "README.md").write_text("Skills.\n", encoding="utf-8")

        assert SkillPackFile(self._app(tmp_path)).names() == ["board", "release"]

    def test_the_shipped_pack_holds_the_skills_of_the_harness(self) -> None:
        assert SkillPackFile().names() == self.SHIPPED

    def test_every_shipped_skill_reads_under_the_name_of_its_folder(self) -> None:
        skills = SkillPackFile().read()

        assert all(isinstance(skill, SkillDefinition) for skill in skills)
        assert [skill.name for skill in skills] == self.SHIPPED

    def test_every_skill_is_read_in_the_order_of_the_names(self, tmp_path: Path) -> None:
        self._skill(tmp_path, "release", self._text("release", "Release.", **{"side-effects": True}))
        self._skill(tmp_path, "board", self._text("board"))

        skills = SkillPackFile(self._app(tmp_path)).read()

        assert [(skill.name, skill.side_effects) for skill in skills] == [("board", False), ("release", True)]
        assert [skill.body.strip() for skill in skills] == ["Show the board.", "Release."]

    def test_the_skills_are_read_once(self, tmp_path: Path) -> None:
        path = self._skill(tmp_path, "board", self._text("board"))
        reader = SkillPackFile(self._app(tmp_path))
        first = reader.read()

        path.unlink()

        assert reader.read() == first

    def test_a_text_parses_into_the_definition_of_the_skill(self) -> None:
        skill = SkillPackFile().parse("board", self._text("board", "Show {{ project.name }}."))

        assert skill.name == "board"
        assert skill.description == self.DESCRIPTION
        assert skill.side_effects is False
        assert skill.body.strip() == "Show {{ project.name }}."

    def test_a_name_that_differs_from_the_folder_is_refused(self, tmp_path: Path) -> None:
        self._skill(tmp_path, "board", self._text("release"))

        with pytest.raises(SESkillPackInvalid):
            SkillPackFile(self._app(tmp_path)).read()

    @pytest.mark.parametrize(
        "text",
        [
            "Show the board.\n",
            "---\nname: board\n",
            "---\n[unclosed\n---\nShow the board.\n",
            "---\njust text\n---\nShow the board.\n",
            "---\nname: board\n---\nShow the board.\n",
        ],
        ids=["no-front-matter", "unclosed-front-matter", "not-yaml", "not-a-mapping", "no-description"],
    )
    def test_a_text_without_a_complete_front_matter_is_refused(self, text: str) -> None:
        with pytest.raises(SESkillPackInvalid):
            SkillPackFile().parse("board", text)

    @pytest.mark.parametrize(
        ("body", "changes"),
        [
            ("Show the board.", {"description": "Shows the board."}),
            ("Show the board.", {"side-effects": "often"}),
            ("Show the board.", {"model": "any"}),
            ("", {}),
        ],
        ids=["no-use-when", "side-effects-not-a-boolean", "unknown-key", "no-body"],
    )
    def test_an_invalid_skill_is_refused_with_its_cause(self, body: str, changes: Dict[str, JsonValue]) -> None:
        with pytest.raises(SESkillPackInvalid) as caught:
            SkillPackFile().parse("board", self._text("board", body, **changes))

        assert caught.value.__cause__ is not None

    def test_a_missing_skill_folder_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESkillPackUnreadable):
            SkillPackFile(self._app(tmp_path)).read()

    def test_a_skill_that_is_not_utf_8_is_refused_as_unreadable(self, tmp_path: Path) -> None:
        self._skill(tmp_path, "board", "").write_bytes(b"\xff\xfe\x00")

        with pytest.raises(SESkillPackUnreadable):
            SkillPackFile(self._app(tmp_path)).read()

    def test_a_refusal_is_logged_at_error(self, caplog: pytest.LogCaptureFixture) -> None:
        with pytest.raises(SESkillPackInvalid):
            SkillPackFile().parse("board", "Show the board.\n")

        assert (self.LOGGER_NAME, logging.ERROR) in [(record.name, record.levelno) for record in caplog.records]
