from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketBranch:
    def test_listing_follows_the_next_address_and_keeps_the_order(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("branch")
        host = RecordedBitbucketHost(git_config)

        branches = asyncio.run(host.list_branches())

        assert branches == [
            GitBranch(name="main", commit="1" * 40),
            GitBranch(name="feature/a", commit="2" * 40),
            GitBranch(name="feature/b", commit="3" * 40),
        ]
        requests = [request for request in server.received if request["method"] == "GET"]
        assert [request["query"] for request in requests] == [{}, {"page": "2"}]

    def test_a_person_deletes_a_short_lived_branch_with_one_delete(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("branch")
        host = RecordedBitbucketHost(git_config, GitCaller.PERSON)

        result = asyncio.run(host.delete_branch("feature/a"))

        assert result is None
        deletes: List[str] = [str(request["path"]) for request in server.received if request["method"] == "DELETE"]
        assert deletes == ["/repositories/acme/demo/refs/branches/feature/a"]

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("name", ["main", "develop"])
    def test_a_reserved_branch_is_refused_and_nothing_is_sent(
        self,
        git_config: GitConfig,
        serve: Callable[[str], RecordedBitbucketServer],
        caller: GitCaller,
        name: str,
    ) -> None:
        server = serve("branch")
        host = RecordedBitbucketHost(git_config, caller)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(host.delete_branch(name))

        assert server.received == []

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    def test_a_push_with_a_lease_degrades_as_a_push_without_one_and_sends_nothing(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer], caller: GitCaller
    ) -> None:
        server = serve("branch")
        host = RecordedBitbucketHost(git_config, caller)

        result = asyncio.run(host.push_branch("feature/a", "2" * 40))

        assert isinstance(result, Degradation)
        assert result.operation == "push_branch"
        assert result == asyncio.run(host.push_branch("feature/a"))
        assert server.received == []

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("name", ["main", "develop"])
    def test_a_push_with_a_lease_to_a_reserved_branch_is_refused_and_nothing_is_sent(
        self,
        git_config: GitConfig,
        serve: Callable[[str], RecordedBitbucketServer],
        caller: GitCaller,
        name: str,
    ) -> None:
        server = serve("branch")
        host = RecordedBitbucketHost(git_config, caller)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(host.push_branch(name, "1" * 40))

        assert server.received == []
