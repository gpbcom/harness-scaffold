from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.team.exception import (
    SEInvalidTeamConfigException,
    SETeamConfigDuplicatePerson,
    SETeamConfigInvalidPeople,
    SETeamConfigUnknownRole,
)


class TestPeopleLoad:
    TEXT: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "languages: []\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools: []\n"
        "team:\n"
        "  people:\n"
        "  - id: ada\n"
        "    name: Ada\n"
        "    git-account: ada-l\n"
        "    roles:\n"
        "    - lead\n"
        "  - id: bob\n"
        "    name: Bob\n"
        "    git-account: bob-b\n"
        "    roles:\n"
        "    - dev\n"
        "  roles:\n"
        "  - name: lead\n"
        "  - name: dev\n"
        "  approvers:\n"
        "    plan:\n"
        "    - lead\n"
        "    push:\n"
        "    - lead\n"
        "    release:\n"
        "    - lead\n"
    )

    @staticmethod
    def a_file(folder: Path, text: str) -> Path:
        path = folder / "harness.yaml"
        path.write_bytes(text.encode("utf-8"))
        return path

    def test_a_file_of_two_people_loads_and_gives_both(self, tmp_path: Path) -> None:
        config = HarnessConfigFile().load(self.a_file(tmp_path, self.TEXT))
        assert config.team is not None
        assert [person.id for person in config.team.people] == ["ada", "bob"]

    @pytest.mark.parametrize(
        ("old", "new", "error_type", "line"),
        [
            ("    - dev\n", "    - ghost\n", SETeamConfigUnknownRole, 23),
            ("  - id: bob\n", "  - id: ada\n", SETeamConfigDuplicatePerson, 20),
            ("git-account: bob-b\n", "git-account: ADA-L\n", SETeamConfigDuplicatePerson, 22),
            ("    roles:\n    - dev\n", "", SETeamConfigInvalidPeople, 20),
            ("    git-account: bob-b\n", "    git-account: bob-b\n    nickname: b\n", SETeamConfigInvalidPeople, 20),
            ("    git-account: bob-b\n", "    git-account: bob-b\n    token: abc\n", SETeamConfigInvalidPeople, 20),
        ],
    )
    def test_a_wrong_person_is_refused_with_the_file_and_the_line(
        self, tmp_path: Path, old: str, new: str, error_type: Type[SEInvalidTeamConfigException], line: int
    ) -> None:
        path = self.a_file(tmp_path, self.TEXT.replace(old, new))
        with pytest.raises(error_type) as caught:
            HarnessConfigFile().load(path)
        assert caught.value.cause.startswith(f"{path}, line {line}: ")

    @pytest.mark.parametrize(
        "text",
        [
            TEXT.replace("  approvers:\n", "  me: ada\n  approvers:\n"),
            TEXT + "colour: blue\n",
        ],
    )
    def test_a_personal_setting_is_refused_in_the_shared_file(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEInvalidHarnessConfigException):
            HarnessConfigFile().load(self.a_file(tmp_path, text))

    def test_an_error_outside_team_keeps_its_message_without_a_line(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path, self.TEXT.replace("languages: []\n", "languages: nope\n"))
        with pytest.raises(SEInvalidHarnessConfigException) as caught:
            HarnessConfigFile().load(path)
        assert caught.value.cause.startswith(f"{path}: ")
        assert not caught.value.cause.startswith(f"{path}, line")

    def test_a_file_written_back_and_loaded_gives_the_same_team(self, tmp_path: Path) -> None:
        file = HarnessConfigFile()
        config = file.load(self.a_file(tmp_path, self.TEXT))
        copy = tmp_path / "copy.yaml"
        file.write(config, copy)
        assert file.load(copy).team == config.team
