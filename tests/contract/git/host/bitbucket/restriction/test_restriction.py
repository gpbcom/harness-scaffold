from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer

RESTRICTIONS = "/repositories/acme/demo/branch-restrictions"


class TestBitbucketRestriction:
    def _writes(self, server: RecordedBitbucketServer) -> List[Dict[str, JsonValue]]:
        return [request for request in server.received if request["method"] in ("PUT", "POST")]

    def test_the_restrictions_of_main_map_to_the_fields_and_notes(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("branch-restriction")
        host = RecordedBitbucketHost(git_config)
        rules = asyncio.run(host.read_branch_protection("main"))
        assert isinstance(rules, BranchProtection)
        assert rules.required_approvals == 2
        assert rules.force_push_allowed is False
        assert rules.signed_commits is False
        assert rules.required_checks == []
        assert len(rules.notes) == 3
        assert "require_passing_builds_to_merge: 2" in rules.notes[0]
        assert "push" in rules.notes[1]
        assert "delete" in rules.notes[2]

    def test_a_branch_with_no_restriction_allows_a_force_push_and_has_no_notes(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("branch-restriction")
        host = RecordedBitbucketHost(git_config)
        rules = asyncio.run(host.read_branch_protection("develop"))
        assert isinstance(rules, BranchProtection)
        assert rules.force_push_allowed is True
        assert rules.notes == []

    def test_a_forbidden_read_is_a_degradation_and_does_not_raise(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("branch-restriction-forbidden")
        host = RecordedBitbucketHost(git_config)
        answer = asyncio.run(host.read_branch_protection("main"))
        assert isinstance(answer, Degradation)
        assert answer.operation == "read_branch_protection"

    def test_a_person_sets_the_protection_with_a_put_and_posts(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("branch-restriction")
        host = RecordedBitbucketHost(git_config, GitCaller.PERSON)
        rules = BranchProtection(branch="release", required_approvals=2, required_checks=["unit"])
        assert asyncio.run(host.set_branch_protection("release", rules)) is None
        writes = self._writes(server)
        assert [request["method"] for request in writes] == ["PUT", "POST", "POST"]
        assert writes[0]["path"] == f"{RESTRICTIONS}/7"
        put = writes[0]["body"]
        assert isinstance(put, dict)
        assert put["kind"] == "require_approvals_to_merge"
        assert put["value"] == 2
        posted: Dict[str, JsonValue] = {}
        for request in writes[1:]:
            assert request["path"] == RESTRICTIONS
            body = request["body"]
            assert isinstance(body, dict)
            posted[str(body["kind"])] = body
        builds = posted["require_passing_builds_to_merge"]
        assert isinstance(builds, dict)
        assert builds["value"] == 1
        assert builds["pattern"] == "release"
        force = posted["force"]
        assert isinstance(force, dict)
        assert "value" not in force

    def test_signed_commits_are_a_degradation_of_set_branch_protection(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("branch-restriction")
        host = RecordedBitbucketHost(git_config, GitCaller.PERSON)
        rules = BranchProtection(branch="release", required_approvals=2, signed_commits=True)
        answer = asyncio.run(host.set_branch_protection("release", rules))
        assert isinstance(answer, Degradation)
        assert answer.operation == "set_branch_protection"

    def test_an_agent_is_refused_set_branch_protection(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("branch-restriction")
        host = RecordedBitbucketHost(git_config)
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(host.set_branch_protection("release", BranchProtection(branch="release", required_approvals=1)))
        assert server.received == []
