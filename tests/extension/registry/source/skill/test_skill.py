from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.extension.registry.source.skill.skill import PackSkillFile
from tests.extension.registry.source.content.helpers import build, skill_files, skill_text


class TestPackSkillFile:
    def test_the_names_are_the_sorted_skill_folders(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", skill_files())

        assert PackSkillFile().names(folder) == ["audit", "deploy"]

    def test_each_skill_file_is_read_as_a_definition(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", skill_files())

        skills = PackSkillFile().read(folder)

        assert [skill.name for skill in skills] == ["audit", "deploy"]
        assert skills[1].description.startswith("Deploys the service.")
        assert skills[1].body.strip() == "Ship the release notes."
        assert skills[1].side_effects is False

    @pytest.mark.parametrize(
        "text",
        [
            "no front matter at all\n",
            "---\nname: deploy\n---\nBody.\n",
            "---\nname: deploy\ndescription: Deploys.\n---\nBody.\n",
            "---\nname: [unclosed\n---\nBody.\n",
            skill_text("deploy", body=""),
            skill_text("other-name"),
            b"---\nname: \xff\n---\nBody.\n",
        ],
    )
    def test_an_invalid_or_misnamed_skill_file_is_refused_naming_the_skill(
        self, tmp_path: Path, text: Union[str, bytes]
    ) -> None:
        folder = build(tmp_path / "pack", {"skills/deploy/SKILL.md": text})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackSkillFile().read(folder)

        assert "deploy" in f"{caught.value.cause} {caught.value.action}"

    def test_a_skill_folder_without_a_skill_file_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {"skills/deploy/notes.md": "# Notes\n"})

        with pytest.raises(SEPackSourceContentError):
            PackSkillFile().read(folder)

    def test_a_skill_file_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {})
        (folder / "skills" / "deploy" / "SKILL.md").mkdir(parents=True)

        with pytest.raises(SEPackSourceContentError):
            PackSkillFile().read(folder)

    @pytest.mark.parametrize("empty", [[], ["skills"]])
    def test_a_pack_with_no_skill_is_refused(self, tmp_path: Path, empty: List[str]) -> None:
        folder = build(tmp_path / "pack", {"README.md": "# Nothing\n"})
        for name in empty:
            (folder / name).mkdir()

        with pytest.raises(SEPackSourceContentError):
            PackSkillFile().read(folder)
