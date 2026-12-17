from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubBranchProtection:
    def test_a_protected_branch_is_read_with_its_checks_and_approvals(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        body: Dict[str, JsonValue] = {
            "required_status_checks": {"strict": True, "contexts": ["ci"]},
            "required_pull_request_reviews": {"required_approving_review_count": 2},
            "allow_force_pushes": {"enabled": False},
        }
        server = replay([exchange("GET", "/repos/octo/demo/branches/develop/protection", body=body)])

        found = adapter(server.site).read_branch_protection("develop")

        assert isinstance(found, BranchProtection)
        assert found.branch == "develop"
        assert found.required_checks == ["ci"]
        assert found.required_approvals == 2
        assert found.force_push_allowed is False

    def test_an_unprotected_branch_is_read_with_a_note(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay(
            [
                exchange(
                    "GET",
                    "/repos/octo/demo/branches/develop/protection",
                    status=404,
                    body={"message": "Branch not protected"},
                )
            ]
        )

        found = adapter(server.site).read_branch_protection("develop")

        assert isinstance(found, BranchProtection)
        assert found.branch == "develop"
        assert found.notes == ["The branch is not protected."]

    def test_a_forbidden_protection_read_is_a_degradation_not_an_error(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay(
            [
                exchange(
                    "GET",
                    "/repos/octo/demo/branches/develop/protection",
                    status=403,
                    body={"message": "Resource not accessible by personal access token"},
                )
            ]
        )

        found = adapter(server.site).read_branch_protection("develop")

        assert isinstance(found, Degradation)
        assert found.operation == "read_branch_protection"

    def test_a_person_sets_the_protection_with_one_put(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        server = replay([exchange("PUT", "/repos/octo/demo/branches/develop/protection", body={"url": "http://x"})])
        rules = BranchProtection(branch="develop", required_checks=["ci"], required_approvals=1)

        done = adapter(server.site, GitCaller.PERSON).set_branch_protection("develop", rules)

        body = server.requests[0]["body"]
        assert done is None
        assert calls(server) == ["PUT /repos/octo/demo/branches/develop/protection"]
        assert isinstance(body, dict)
        checks = body["required_status_checks"]
        reviews = body["required_pull_request_reviews"]
        assert isinstance(checks, dict)
        assert isinstance(reviews, dict)
        assert checks["contexts"] == ["ci"]
        assert reviews["required_approving_review_count"] == 1
        assert body["allow_force_pushes"] is False

    def test_signed_commits_are_required_with_a_second_post(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        server = replay(
            [
                exchange("PUT", "/repos/octo/demo/branches/develop/protection", body={"url": "http://x"}),
                exchange(
                    "POST", "/repos/octo/demo/branches/develop/protection/required_signatures", body={"enabled": True}
                ),
            ]
        )
        rules = BranchProtection(branch="develop", signed_commits=True)

        done = adapter(server.site, GitCaller.PERSON).set_branch_protection("develop", rules)

        assert done is None
        assert calls(server) == [
            "PUT /repos/octo/demo/branches/develop/protection",
            "POST /repos/octo/demo/branches/develop/protection/required_signatures",
        ]
        assert server.unmatched == []
