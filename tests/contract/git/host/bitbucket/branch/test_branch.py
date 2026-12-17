from __future__ import annotations

# Standard library imports
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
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

        branches = host.list_branches()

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

        result = host.delete_branch("feature/a")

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
            host.delete_branch(name)

        assert server.received == []
