from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, Optional, Union

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnreachableError
from hscaffold.module.lifecycle.identity.identity import Identity
from tests.module.lifecycle.identity.team_host import TeamHost

TEAM = {
    "people": [
        {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]},
        {"id": "bob", "name": "Bob Stone", "git-account": "bob-stone", "roles": ["developer"]},
        {"id": "cleo", "name": "Cleo Lee", "git-account": "cleo-lee", "roles": ["developer"], "active": False},
    ],
    "roles": [{"name": "lead"}, {"name": "developer"}],
    "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
}


def an_account(login: str, kind: str = "person") -> GitAccount:
    return GitAccount.model_validate({"login": login, "kind": kind})


class TestIdentity:
    @pytest.fixture
    def team(self) -> TeamConfig:
        return TeamConfig.model_validate(TEAM)

    @pytest.fixture
    def settings(self, tmp_path: Path) -> PersonalSettingsFile:
        return PersonalSettingsFile(home=tmp_path)

    def _identity(
        self,
        team: TeamConfig,
        settings: PersonalSettingsFile,
        current: Optional[Union[GitAccount, Degradation, SEGitHostError]] = None,
        accounts: bool = True,
        known: Optional[Dict[str, GitAccount]] = None,
    ) -> Identity:
        host = TeamHost.holding(current, known, accounts)(GitConfig.model_validate({"host": "github"}))
        return Identity(team, host, settings)

    def test_a_host_with_accounts_is_not_self_stated(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        assert self._identity(team, settings, an_account("ana-martin")).self_stated() is False

    def test_a_host_without_accounts_is_self_stated(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        assert self._identity(team, settings, accounts=False).self_stated() is True

    def test_the_account_of_the_credential_gives_its_person(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        account, person = asyncio.run(self._identity(team, settings, an_account("ana-martin")).resolve())
        assert account == an_account("ana-martin")
        assert person is not None
        assert person.id == "ana"

    def test_the_login_is_compared_whatever_its_case(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        _, person = asyncio.run(self._identity(team, settings, an_account("Bob-STONE")).resolve())
        assert person is not None
        assert person.id == "bob"

    def test_the_personal_settings_do_not_count_on_a_host_with_accounts(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        settings.record_me("bob")
        _, person = asyncio.run(self._identity(team, settings, an_account("ana-martin")).resolve())
        assert person is not None
        assert person.id == "ana"

    def test_an_account_of_no_person_gives_the_account_and_no_person(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        account, person = asyncio.run(self._identity(team, settings, an_account("stranger")).resolve())
        assert account == an_account("stranger")
        assert person is None

    def test_an_automation_is_no_person_even_with_the_login_of_one(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        robot = an_account("ana-martin", "automation")
        account, person = asyncio.run(self._identity(team, settings, robot).resolve())
        assert account == robot
        assert person is None

    def test_a_person_who_left_is_no_person(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        account, person = asyncio.run(self._identity(team, settings, an_account("cleo-lee")).resolve())
        assert account == an_account("cleo-lee")
        assert person is None

    def test_a_degradation_gives_no_account_and_no_person(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        degradation = Degradation(operation="current_account", reason="Cannot tell.", instead="Ask.")
        assert asyncio.run(self._identity(team, settings, degradation).resolve()) == (None, None)

    def test_a_host_error_propagates(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        error = SEGitHostUnreachableError("github", "current_account", "The host cannot be reached.", "Retry.")
        with pytest.raises(SEGitHostUnreachableError):
            asyncio.run(self._identity(team, settings, error).resolve())

    def test_a_self_stated_host_gives_the_person_stated_and_no_account(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        settings.record_me("bob")
        account, person = asyncio.run(self._identity(team, settings, accounts=False).resolve())
        assert account is None
        assert person is not None
        assert person.id == "bob"

    def test_a_self_stated_host_is_never_called(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        settings.record_me("ana")
        host = TeamHost.holding(an_account("bob-stone"), accounts=False)(GitConfig.model_validate({"host": "github"}))
        assert asyncio.run(Identity(team, host, settings).resolve())[1] is not None
        assert host.calls == []

    def test_a_self_stated_host_with_nothing_stated_gives_nobody(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        assert asyncio.run(self._identity(team, settings, accounts=False).resolve()) == (None, None)

    @pytest.mark.parametrize("stated", ["stranger", "cleo"])
    def test_a_stated_id_of_no_active_person_gives_nobody(
        self, team: TeamConfig, settings: PersonalSettingsFile, stated: str
    ) -> None:
        settings.record_me(stated)
        assert asyncio.run(self._identity(team, settings, accounts=False).resolve()) == (None, None)
