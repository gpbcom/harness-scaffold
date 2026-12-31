from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.module.board.claim.exception import SEClaimAccountUnverified, SEClaimPersonUnknown
from hscaffold.module.board.claim.person.person import Claimant
from hscaffold.module.lifecycle.identity.identity import Identity
from tests.module.lifecycle.identity.team_host import TeamHost

TEAM = {
    "people": [
        {
            "id": "ana",
            "name": "Ana Martin",
            "git-account": "ana-martin",
            "roles": ["lead"],
            "email": "ana@example.test",
        },
        {"id": "bob", "name": "Bob Stone", "git-account": "bob-stone", "roles": ["developer"]},
        {"id": "cleo", "name": "Cleo Lee", "git-account": "cleo-lee", "roles": ["developer"], "active": False},
    ],
    "roles": [{"name": "lead", "take-over": True}, {"name": "developer", "take-over": False}],
    "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
}


class TestClaimant:
    @pytest.fixture
    def team(self) -> TeamConfig:
        return TeamConfig.model_validate(TEAM)

    @pytest.fixture
    def settings(self, tmp_path: Path) -> PersonalSettingsFile:
        return PersonalSettingsFile(home=tmp_path)

    def _claimant(
        self,
        team: TeamConfig,
        settings: PersonalSettingsFile,
        login: Optional[str] = None,
        accounts: bool = True,
    ) -> Claimant:
        current = GitAccount.model_validate({"login": login, "kind": "person"}) if login else None
        host = TeamHost.holding(current, accounts=accounts)(GitConfig.model_validate({"host": "github"}))
        return Claimant(team, Identity(team, host, settings))

    def test_a_stated_person_is_verified_as_stated(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        settings.record_me("bob")
        person, verification = asyncio.run(self._claimant(team, settings, accounts=False).verified())
        assert person.id == "bob"
        assert verification == ClaimVerification.STATED

    def test_a_host_account_that_resolves_is_verified_by_the_host_credential(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        person, verification = asyncio.run(self._claimant(team, settings, "ana-martin").verified())
        assert person.id == "ana"
        assert verification == ClaimVerification.HOST_CREDENTIAL

    def test_nothing_stated_is_unverified_and_names_the_whoami_command(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        with pytest.raises(SEClaimAccountUnverified) as caught:
            asyncio.run(self._claimant(team, settings, accounts=False).verified())
        assert "hscaffold whoami --set" in caught.value.action

    def test_a_host_without_a_credential_account_is_unverified(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        with pytest.raises(SEClaimAccountUnverified):
            asyncio.run(self._claimant(team, settings, accounts=False).verified())

    @pytest.mark.parametrize("login", ["stranger", "cleo-lee"])
    def test_an_account_of_no_active_person_is_an_unknown_person(
        self, team: TeamConfig, settings: PersonalSettingsFile, login: str
    ) -> None:
        with pytest.raises(SEClaimPersonUnknown):
            asyncio.run(self._claimant(team, settings, login).verified())

    @pytest.mark.parametrize("stated", ["stranger", "cleo"])
    def test_a_stated_id_of_no_active_person_is_refused(
        self, team: TeamConfig, settings: PersonalSettingsFile, stated: str
    ) -> None:
        settings.record_me(stated)
        with pytest.raises((SEClaimPersonUnknown, SEClaimAccountUnverified)):
            asyncio.run(self._claimant(team, settings, accounts=False).verified())

    def test_the_receiver_is_the_active_person_of_the_id(
        self, team: TeamConfig, settings: PersonalSettingsFile
    ) -> None:
        assert self._claimant(team, settings).receiver("bob").id == "bob"

    @pytest.mark.parametrize("person_id", ["cleo", "nobody"])
    def test_the_receiver_of_an_inactive_or_unknown_id_is_refused_with_the_active_ids(
        self, team: TeamConfig, settings: PersonalSettingsFile, person_id: str
    ) -> None:
        with pytest.raises(SEClaimPersonUnknown) as caught:
            self._claimant(team, settings).receiver(person_id)
        assert "ana" in caught.value.action
        assert "bob" in caught.value.action
        assert "cleo" not in caught.value.action

    def test_no_email_appears_in_a_refusal(self, team: TeamConfig, settings: PersonalSettingsFile) -> None:
        with pytest.raises(SEClaimPersonUnknown) as caught:
            self._claimant(team, settings).receiver("nobody")
        assert "@" not in f"{caught.value.cause} {caught.value.action}"

    @pytest.mark.parametrize(("person_id", "allowed"), [("ana", True), ("bob", False)])
    def test_only_a_role_with_take_over_can_take_over(
        self, team: TeamConfig, settings: PersonalSettingsFile, person_id: str, allowed: bool
    ) -> None:
        claimant = self._claimant(team, settings)
        assert claimant.can_take_over(claimant.receiver(person_id)) is allowed
