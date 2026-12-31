from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.reader.reader import BitbucketReader
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketAccess:
    def test_check_access_reports_the_scopes_held_against_the_ones_needed(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("access")
        access = asyncio.run(RecordedBitbucketHost(git_config).check_access())
        assert isinstance(access, GitAccess)
        assert access.account.login == "ada"
        assert access.scopes == ["account", "pullrequest:write", "repository:write"]
        assert access.needed_scopes == list(BitbucketReader.NEEDED_SCOPES)
        assert access.needed_scopes == ["account", "pullrequest:write", "repository:admin", "repository:write"]
        assert access.missing_scopes == ["repository:admin"]

    def test_an_answer_without_the_scopes_header_leaves_every_needed_scope_missing(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("access")
        host = RecordedBitbucketHost(git_config)
        asyncio.run(host.check_access())
        access = asyncio.run(host.check_access())
        assert isinstance(access, GitAccess)
        assert access.scopes == []
        assert access.missing_scopes == ["account", "pullrequest:write", "repository:admin", "repository:write"]

    def test_the_request_carries_the_bearer_token(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("access")
        asyncio.run(RecordedBitbucketHost(git_config).check_access())
        received = server.received[0]["headers"]
        assert isinstance(received, dict)
        headers = {str(key).lower(): value for key, value in received.items()}
        assert headers["authorization"] == "Bearer recorded-bitbucket-token"

    def test_the_current_account_is_a_person(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("access")
        account = asyncio.run(RecordedBitbucketHost(git_config).current_account())
        assert isinstance(account, GitAccount)
        assert account.login == "ada"
        assert account.display_name == "Ada Lovelace"
        assert account.kind == GitAccountKind.PERSON

    def test_an_account_that_is_not_a_user_is_automation(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("access")
        account = asyncio.run(RecordedBitbucketHost(git_config).find_account("bot"))
        assert isinstance(account, GitAccount)
        assert account.kind == GitAccountKind.AUTOMATION

    def test_an_unknown_account_is_none(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("access")
        assert asyncio.run(RecordedBitbucketHost(git_config).find_account("ghost")) is None
