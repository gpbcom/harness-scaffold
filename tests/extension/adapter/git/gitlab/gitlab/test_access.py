from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, List

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabAdapterAccess:
    def test_the_adapter_has_every_capability_the_pipeline_included(self) -> None:
        assert GitLabAdapter.ID == "gitlab"
        assert frozenset(GitHostCapability) == GitLabAdapter.CAPABILITIES
        assert GitHostCapability.PIPELINE in GitLabAdapter.CAPABILITIES

    def test_the_adapter_needs_the_api_scope(self) -> None:
        assert GitLabAdapter.NEEDED_SCOPES == ("api",)

    def test_the_access_holds_the_account_the_scopes_and_the_needed_scopes(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        token: str,
    ) -> None:
        server = serve("access")

        access = asyncio.run(adapter(server).check_access())

        assert isinstance(access, GitAccess)
        assert access.account.login == "alice"
        assert access.scopes == ["api", "read_user"]
        assert access.needed_scopes == ["api"]
        assert paths(server) == ["GET /api/v4/user", "GET /api/v4/personal_access_tokens/self"]
        assert set(server.tokens) == {token}

    def test_a_token_whose_scopes_cannot_be_read_degrades_check_access(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("access")
        gitlab = adapter(server)
        assert isinstance(asyncio.run(gitlab.check_access()), GitAccess)

        done = asyncio.run(gitlab.check_access())

        assert isinstance(done, Degradation)
        assert done.operation == "check_access"
        assert done.reason == "GitLab did not give the scopes of the token."
        assert done.instead == "Give the gitlab token the scope api."

    def test_the_current_account_is_the_user_of_the_token(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("access")

        account = asyncio.run(adapter(server).current_account())

        assert isinstance(account, GitAccount)
        assert account.login == "alice"

    def test_an_account_is_found_by_its_handle(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("access")

        account = asyncio.run(adapter(server).find_account("bob"))

        assert isinstance(account, GitAccount)
        assert account.login == "bob"

    def test_an_unknown_handle_gives_none(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("access")

        assert asyncio.run(adapter(server).find_account("nobody")) is None
