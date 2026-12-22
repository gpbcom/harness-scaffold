from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.people.account.account import PeopleAccounts
from hscaffold.core.config.people.exception import SEPeopleAccountAutomation, SEPeopleAccountUnknown
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class TestPeopleAccounts:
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

    @staticmethod
    def an_accounts(
        path: Path,
        text: str,
        calls: List[str],
        known: Optional[Dict[str, Optional[Union[GitAccount, Degradation]]]] = None,
    ) -> PeopleAccounts:
        path.write_text(text, encoding="utf-8")
        team = TeamConfig.model_validate(yaml.safe_load(text)["team"])
        answers = known if known is not None else {}

        def find(login: str) -> Optional[Union[GitAccount, Degradation]]:
            calls.append(login)
            return answers.get(login, GitAccount(login=login))

        return PeopleAccounts(path, team, find)

    def test_line_of_gives_the_line_in_the_file(self, tmp_path: Path) -> None:
        accounts = self.an_accounts(tmp_path / "harness.yaml", self.TEXT, [])
        assert accounts.line_of(("team", "people", 1, "git-account")) == 10

    def test_check_passes_when_every_account_is_a_person(self, tmp_path: Path) -> None:
        calls: List[str] = []
        self.an_accounts(tmp_path / "harness.yaml", self.TEXT, calls).check()
        assert calls == ["ada-l", "bob-b"]

    def test_an_unknown_account_is_refused_with_the_line_the_person_and_the_account(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        accounts = self.an_accounts(path, self.TEXT, [], {"bob-b": None})
        with pytest.raises(SEPeopleAccountUnknown) as caught:
            accounts.check()
        cause = caught.value.cause
        assert cause.startswith(f"{path}, line 10: ")
        assert "bob" in cause
        assert "bob-b" in cause

    def test_an_automation_account_is_refused_with_the_line_the_person_and_the_account(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        robot = GitAccount(login="ada-l", kind=GitAccountKind.AUTOMATION)
        accounts = self.an_accounts(path, self.TEXT, [], {"ada-l": robot})
        with pytest.raises(SEPeopleAccountAutomation) as caught:
            accounts.check()
        cause = caught.value.cause
        assert cause.startswith(f"{path}, line 5: ")
        assert "ada" in cause
        assert "ada-l" in cause

    def test_the_first_wrong_person_stops_the_check(self, tmp_path: Path) -> None:
        calls: List[str] = []
        accounts = self.an_accounts(tmp_path / "harness.yaml", self.TEXT, calls, {"ada-l": None})
        with pytest.raises(SEPeopleAccountUnknown):
            accounts.check()
        assert calls == ["ada-l"]

    def test_a_degradation_is_skipped(self, tmp_path: Path) -> None:
        off = Degradation(operation="account", reason="Plain Git has no account.", instead="Say who you are.", off=True)
        calls: List[str] = []
        self.an_accounts(tmp_path / "harness.yaml", self.TEXT, calls, {"ada-l": off, "bob-b": off}).check()
        assert calls == ["ada-l", "bob-b"]

    def test_a_person_who_is_not_active_is_skipped_without_a_call(self, tmp_path: Path) -> None:
        text = self.TEXT.replace("    git-account: bob-b\n", "    git-account: bob-b\n    active: false\n")
        calls: List[str] = []
        self.an_accounts(tmp_path / "harness.yaml", text, calls, {"bob-b": None}).check()
        assert calls == ["ada-l"]

    def test_an_error_of_find_propagates(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_text(self.TEXT, encoding="utf-8")
        team = TeamConfig.model_validate(yaml.safe_load(self.TEXT)["team"])

        def find(login: str) -> Optional[Union[GitAccount, Degradation]]:
            raise ConnectionError(login)

        with pytest.raises(ConnectionError):
            PeopleAccounts(path, team, find).check()
