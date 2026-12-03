from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.publishing.branch_publisher import BranchPublisher


class TestBranchPublisherRules:
    @pytest.mark.parametrize(
        ("branch", "base"), [("feature/x", "develop"), ("bugfix/x", "develop"), ("hotfix/1.0.1", "master")]
    )
    def test_a_hotfix_goes_to_master_and_any_other_branch_to_develop(self, branch: str, base: str) -> None:
        assert BranchPublisher().base_of(branch) == base

    @pytest.mark.parametrize("branch", ["develop", "master", "main", "feature/tickets", "release/1.0", "wip"])
    def test_a_branch_that_is_not_the_persons_own_is_refused(self, branch: str) -> None:
        assert BranchPublisher().refusal(branch)

    def test_a_feature_branch_is_not_refused(self) -> None:
        assert BranchPublisher().refusal("feature/harness-x") is None
