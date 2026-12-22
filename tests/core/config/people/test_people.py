from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.people.exception import SEPeopleAccountAutomation, SEPeopleAccountUnknown
from hscaffold.core.config.people.people import People
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class TestPeople:
    TEXT: ClassVar[str] = (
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
        "    - lead\n"
        "  roles:\n"
        "  - name: lead\n"
        "  approvers:\n"
        "    plan:\n"
        "    - lead\n"
        "    push:\n"
        "    - lead\n"
        "    release:\n"
        "    - lead\n"
    )

    BLOCK: ClassVar[str] = (
        "project:\n"
        "  name: acme\n"
        "team:\n"
        "  people:\n"
        "  - id: ada\n"
        "    name: Ada\n"
        "    git-account: ada-l\n"
        "    roles:\n"
        "    - lead\n"
        "  - id: bob\n"
        "    git-account: bob-b\n"
        "  roles:\n"
        "  - name: lead\n"
    )

    @staticmethod
    def a_team(text: str) -> TeamConfig:
        return TeamConfig.model_validate(yaml.safe_load(text)["team"])

    @staticmethod
    def a_finder(
        calls: List[str], known: Optional[Dict[str, Optional[Union[GitAccount, Degradation]]]] = None
    ) -> Callable[[str], Optional[Union[GitAccount, Degradation]]]:
        answers = known if known is not None else {}

        def find(login: str) -> Optional[Union[GitAccount, Degradation]]:
            calls.append(login)
            return answers.get(login, GitAccount(login=login))

        return find

    @staticmethod
    def a_people(path: Path, text: str) -> People:
        path.write_text(text, encoding="utf-8")
        return People(path)

    def test_line_of_gives_the_line_in_the_file(self, tmp_path: Path) -> None:
        people = self.a_people(tmp_path / "harness.yaml", self.TEXT)
        assert people.line_of(("team", "people", 1, "git-account")) == 10

    def test_line_of_gives_none_when_the_file_cannot_be_read(self, tmp_path: Path) -> None:
        assert People(tmp_path / "missing.yaml").line_of(("team",)) is None

    def test_check_passes_when_every_account_is_a_person(self, tmp_path: Path) -> None:
        calls: List[str] = []
        people = self.a_people(tmp_path / "harness.yaml", self.TEXT)
        people.check(self.a_team(self.TEXT), self.a_finder(calls))
        assert calls == ["ada-l", "bob-b"]

    def test_an_unknown_account_is_refused_with_the_line_the_person_and_the_account(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        people = self.a_people(path, self.TEXT)
        with pytest.raises(SEPeopleAccountUnknown) as caught:
            people.check(self.a_team(self.TEXT), self.a_finder([], {"bob-b": None}))
        cause = caught.value.cause
        assert cause.startswith(f"{path}, line 10: ")
        assert "bob" in cause
        assert "bob-b" in cause

    def test_an_automation_account_is_refused_with_the_line_the_person_and_the_account(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        robot = GitAccount(login="ada-l", kind=GitAccountKind.AUTOMATION)
        people = self.a_people(path, self.TEXT)
        with pytest.raises(SEPeopleAccountAutomation) as caught:
            people.check(self.a_team(self.TEXT), self.a_finder([], {"ada-l": robot}))
        cause = caught.value.cause
        assert cause.startswith(f"{path}, line 5: ")
        assert "ada" in cause
        assert "ada-l" in cause

    def test_the_first_wrong_person_stops_the_check(self, tmp_path: Path) -> None:
        calls: List[str] = []
        people = self.a_people(tmp_path / "harness.yaml", self.TEXT)
        with pytest.raises(SEPeopleAccountUnknown):
            people.check(self.a_team(self.TEXT), self.a_finder(calls, {"ada-l": None}))
        assert calls == ["ada-l"]

    def test_a_degradation_is_skipped(self, tmp_path: Path) -> None:
        off = Degradation(operation="account", reason="Plain Git has no account.", instead="Say who you are.", off=True)
        calls: List[str] = []
        people = self.a_people(tmp_path / "harness.yaml", self.TEXT)
        people.check(self.a_team(self.TEXT), self.a_finder(calls, {"ada-l": off, "bob-b": off}))
        assert calls == ["ada-l", "bob-b"]

    def test_a_person_who_is_not_active_is_skipped_without_a_call(self, tmp_path: Path) -> None:
        text = self.TEXT.replace("    git-account: bob-b\n", "    git-account: bob-b\n    active: false\n")
        calls: List[str] = []
        people = self.a_people(tmp_path / "harness.yaml", text)
        people.check(self.a_team(text), self.a_finder(calls, {"bob-b": None}))
        assert calls == ["ada-l"]

    def test_an_error_of_find_propagates(self, tmp_path: Path) -> None:
        people = self.a_people(tmp_path / "harness.yaml", self.TEXT)

        def find(login: str) -> Optional[Union[GitAccount, Degradation]]:
            raise ConnectionError(login)

        with pytest.raises(ConnectionError):
            people.check(self.a_team(self.TEXT), find)

    @pytest.mark.parametrize(
        ("location", "line"),
        [
            (("project",), 1),
            (("team",), 3),
            (("team", "people"), 4),
            (("project", "name"), 2),
            (("team", "people", 0), 5),
            (("team", "people", 1), 10),
            (("team", "people", 0, "git-account"), 7),
            (("team", "people", 1, "git-account"), 11),
            (("team", "people", 0, "roles"), 8),
            (("team", "people", 0, "roles", 0), 9),
            (("team", "roles", 0, "name"), 13),
        ],
    )
    def test_a_key_or_a_list_item_gives_its_own_line(
        self, tmp_path: Path, location: Tuple[Union[str, int], ...], line: int
    ) -> None:
        assert People(tmp_path / "harness.yaml").find(self.BLOCK, location) == line

    def test_flow_style_gives_the_line_of_the_item(self, tmp_path: Path) -> None:
        text = "team:\n  people: [\n    {id: ada, git-account: a},\n    {id: bob, git-account: b}\n  ]\n"
        finder = People(tmp_path / "harness.yaml")
        assert finder.find(text, ("team", "people")) == 2
        assert finder.find(text, ("team", "people", 0)) == 3
        assert finder.find(text, ("team", "people", 1)) == 4
        assert finder.find(text, ("team", "people", 1, "git-account")) == 4

    def test_comments_and_blank_lines_are_counted(self, tmp_path: Path) -> None:
        text = "# the team\n\nteam:\n  # who\n\n  people:\n\n  # first\n  - id: ada\n"
        finder = People(tmp_path / "harness.yaml")
        assert finder.find(text, ("team", "people")) == 6
        assert finder.find(text, ("team", "people", 0)) == 9
        assert finder.find(text, ("team", "people", 0, "id")) == 9

    def test_crlf_line_ends_give_the_same_lines(self, tmp_path: Path) -> None:
        text = self.BLOCK.replace("\n", "\r\n")
        assert People(tmp_path / "harness.yaml").find(text, ("team", "people", 1, "git-account")) == 11

    @pytest.mark.parametrize(
        ("location", "line"),
        [
            (("team", "people", 5), 4),
            (("team", "people", 0, "email"), 5),
            (("team", "people", 0, "roles", 3), 8),
            (("team", "approvers", "plan"), 3),
            (("project", "name", "deeper"), 2),
        ],
    )
    def test_a_missing_step_gives_the_line_of_the_last_step_found(
        self, tmp_path: Path, location: Tuple[Union[str, int], ...], line: int
    ) -> None:
        assert People(tmp_path / "harness.yaml").find(self.BLOCK, location) == line

    def test_a_missing_first_step_gives_none(self, tmp_path: Path) -> None:
        assert People(tmp_path / "harness.yaml").find(self.BLOCK, ("colour",)) is None

    def test_an_empty_location_gives_none(self, tmp_path: Path) -> None:
        assert People(tmp_path / "harness.yaml").find(self.BLOCK, ()) is None

    @pytest.mark.parametrize("text", ["", "\n\n", "# only a comment\n"])
    def test_a_text_that_holds_no_yaml_node_gives_none(self, tmp_path: Path, text: str) -> None:
        result: Optional[int] = People(tmp_path / "harness.yaml").find(text, ("team",))
        assert result is None
