from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import Dict, Optional, Union

import pytest

from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.module.ticket.approval.approver.approver import Approver
from hscaffold.module.ticket.approval.exception import (
    SEApprovalByAgent,
    SEApprovalCredentialMissing,
    SEApprovalNotInTeam,
)
from tests.module.lifecycle.identity.team_host import TeamHost

TEAM = {
    "people": [
        {
            "id": "ana",
            "name": "Ana Martin",
            "git-account": "ana-martin",
            "roles": ["lead"],
            "email": "ana@example.com",
        },
        {"id": "ben", "name": "Ben Stone", "git-account": "ben-stone", "roles": ["developer"]},
        {
            "id": "cleo",
            "name": "Cleo Lee",
            "git-account": "cleo-lee",
            "roles": ["developer"],
            "email": "cleo@example.com",
            "active": False,
        },
    ],
    "roles": [{"name": "lead"}, {"name": "developer"}],
    "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
}


def an_account(login: str, kind: str = "person") -> GitAccount:
    return GitAccount.model_validate({"login": login, "kind": kind})


class TestApprover:
    @pytest.fixture
    def team(self) -> TeamConfig:
        return TeamConfig.model_validate(TEAM)

    @pytest.fixture
    def repository(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        empty = tmp_path / "empty.gitconfig"
        empty.write_text("", encoding="utf-8")
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
        monkeypatch.setenv("GIT_CONFIG_SYSTEM", str(empty))
        root = tmp_path / "repository"
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        return root

    def _set_email(self, root: Path, email: str) -> None:
        subprocess.run(["git", "-C", str(root), "config", "user.email", email], check=True)

    def _approver(
        self,
        root: Path,
        team: TeamConfig,
        current: Optional[Union[GitAccount, Degradation, SEGitHostError]] = None,
        accounts: bool = True,
        environment: Optional[Dict[str, str]] = None,
    ) -> Approver:
        host = TeamHost.holding(current, None, accounts)(GitConfig.model_validate({"host": "github"}))
        return Approver(root, team, host, environment if environment is not None else {})

    @pytest.mark.parametrize("value", ["1", "ticket-run"])
    def test_an_agent_is_refused(self, repository: Path, team: TeamConfig, value: str) -> None:
        approver = self._approver(repository, team, an_account("ana-martin"), environment={"HSCAFFOLD_AGENT": value})
        assert approver.by_agent() is True
        with pytest.raises(SEApprovalByAgent):
            approver.refuse_agent()

    @pytest.mark.parametrize("environment", [{}, {"HSCAFFOLD_AGENT": ""}])
    def test_an_empty_or_unset_agent_variable_passes(
        self, repository: Path, team: TeamConfig, environment: Dict[str, str]
    ) -> None:
        approver = self._approver(repository, team, an_account("ana-martin"), environment=environment)
        assert approver.by_agent() is False
        approver.refuse_agent()

    def test_find_refuses_an_agent_before_calling_the_host(self, repository: Path, team: TeamConfig) -> None:
        host = TeamHost.holding(an_account("ana-martin"))(GitConfig.model_validate({"host": "github"}))
        approver = Approver(repository, team, host, {"HSCAFFOLD_AGENT": "1"})
        with pytest.raises(SEApprovalByAgent):
            asyncio.run(approver.find())
        assert host.calls == []

    def test_a_verified_person_account_gives_its_person(self, repository: Path, team: TeamConfig) -> None:
        person, account = asyncio.run(self._approver(repository, team, an_account("ana-martin")).find())
        assert person.id == "ana"
        assert account == "ana-martin"

    @pytest.mark.parametrize(
        "account",
        [an_account("ana-martin", "automation"), an_account("stranger"), an_account("cleo-lee")],
        ids=["a-bot", "an-unknown-login", "an-inactive-person"],
    )
    def test_an_account_of_no_active_person_is_refused(
        self, repository: Path, team: TeamConfig, account: GitAccount
    ) -> None:
        with pytest.raises(SEApprovalNotInTeam):
            asyncio.run(self._approver(repository, team, account).find())

    def test_a_missing_credential_is_refused_with_the_command_to_set_it(
        self, repository: Path, team: TeamConfig
    ) -> None:
        error = SEGitHostUnauthorizedError("github", "current_account", "The credential is missing.", "Set it.")
        with pytest.raises(SEApprovalCredentialMissing) as raised:
            asyncio.run(self._approver(repository, team, error).find())
        assert "hscaffold credentials set" in raised.value.action

    def test_a_host_without_accounts_gives_the_git_user(self, repository: Path, team: TeamConfig) -> None:
        self._set_email(repository, "ana@example.com")
        person, account = asyncio.run(self._approver(repository, team, accounts=False).find())
        assert person.id == "ana"
        assert account == "git config"

    @pytest.mark.parametrize(
        "current",
        [
            Degradation(operation="current_account", reason="Cannot tell.", instead="Ask."),
            SEGitHostError("github", "current_account", "The host failed.", "Retry."),
        ],
        ids=["a-degradation", "a-host-error"],
    )
    def test_a_degraded_or_failing_host_gives_the_git_user(
        self, repository: Path, team: TeamConfig, current: Union[Degradation, SEGitHostError]
    ) -> None:
        self._set_email(repository, "ana@example.com")
        person, account = asyncio.run(self._approver(repository, team, current).find())
        assert person.id == "ana"
        assert account == "git config"

    def test_the_email_is_matched_whatever_its_case(self, repository: Path, team: TeamConfig) -> None:
        self._set_email(repository, "ANA@Example.COM")
        person, account = asyncio.run(self._approver(repository, team, accounts=False).find())
        assert person.id == "ana"
        assert account == "git config"

    @pytest.mark.parametrize("email", ["nobody@example.com", "cleo@example.com"])
    def test_an_email_of_no_active_person_is_refused(self, repository: Path, team: TeamConfig, email: str) -> None:
        self._set_email(repository, email)
        with pytest.raises(SEApprovalNotInTeam):
            asyncio.run(self._approver(repository, team, accounts=False).find())

    def test_no_email_at_all_is_refused(self, repository: Path, team: TeamConfig) -> None:
        with pytest.raises(SEApprovalNotInTeam):
            asyncio.run(self._approver(repository, team, accounts=False).find())
