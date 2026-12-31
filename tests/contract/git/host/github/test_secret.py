from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List, Type

# Third-party imports
import keyring.backends.null
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubSecrecy:
    def test_the_token_is_in_no_log_record_no_answer_and_no_error(
        self,
        github_class: Type[GitHubAdapter],
        git_config: GitConfig,
        replay: GitHubReplay,
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        person = github_class(git_config, GitCaller.PERSON)
        agent = github_class(git_config, GitCaller.AGENT)
        texts: List[str] = []
        for answer in (
            asyncio.run(person.check_access()),
            asyncio.run(person.current_account()),
            asyncio.run(person.open_pull_request("feature", "main", "title", "body")),
            asyncio.run(person.get_pull_request(1)),
            asyncio.run(person.list_pull_requests(PullRequestState.OPEN)),
            asyncio.run(person.merge_pull_request(1)),
            asyncio.run(person.set_branch_protection("feature", BranchProtection(branch="feature"))),
            asyncio.run(person.start_workflow("ci", "feature", {})),
            asyncio.run(person.create_release("v1", "notes")),
        ):
            texts.append(repr(answer))
        with pytest.raises(SEGitHostError) as refusal:
            asyncio.run(agent.merge_pull_request(1))
        texts.append(str(refusal.value))
        assert replay.unmatched == []
        assert token not in "\n".join(texts)
        assert all(token not in record.getMessage() for record in caplog.records)

    def test_a_missing_token_is_refused_naming_the_variable_and_the_command_but_no_token(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("HSCAFFOLD_GITHUB_TOKEN", raising=False)
        store = CredentialStore(environment={}, backend=keyring.backends.null.Keyring())
        adapter = github_class(git_config, GitCaller.PERSON, store=store)
        with pytest.raises(SEGitHostUnauthorizedError) as refusal:
            asyncio.run(adapter.check_access())
        text = str(refusal.value)
        assert "github" in text
        assert "hscaffold credentials set github" in text
        assert "HSCAFFOLD_GITHUB_TOKEN" in text
        assert "ghp_" not in text
