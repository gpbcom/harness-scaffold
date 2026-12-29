from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.contract import GitHostContract
from tests.contract.git.host.fake.host import FakeGitHost
from tests.contract.git.host.fake.incomplete_git_host import IncompleteGitHost
from tests.contract.git.host.fake.limited_git_host import LimitedGitHost


class TestGitHostContractFailures:
    @pytest.mark.parametrize("operation", GitHostAdapter.OPERATIONS)
    def test_an_adapter_missing_one_operation_fails_naming_it_and_the_class(self, operation: str) -> None:
        adapter_class = IncompleteGitHost().without(operation)

        with pytest.raises(AssertionError) as caught:
            GitHostContract().check_operations(adapter_class)

        assert operation in str(caught.value)
        assert adapter_class.__name__ in str(caught.value)

    @pytest.mark.parametrize("operation", GitHostAdapter.OPERATIONS)
    def test_the_incomplete_class_holds_every_other_operation(self, operation: str) -> None:
        adapter_class = IncompleteGitHost().without(operation)

        present = [name for name in GitHostAdapter.OPERATIONS if hasattr(adapter_class, name)]

        assert sorted([*present, operation]) == sorted(GitHostAdapter.OPERATIONS)
        assert not issubclass(adapter_class, GitHostAdapter)

    def test_an_adapter_whose_reserved_operation_lets_an_agent_through_fails_naming_it(
        self, git_config: GitConfig
    ) -> None:
        unguarded = type(
            "UnguardedMerge",
            (FakeGitHost,),
            {"merge_pull_request": lambda self, number: self._merge_pull_request(number)},
        )

        with pytest.raises(AssertionError) as caught:
            GitHostContract().check_reserved(unguarded, git_config)

        assert "merge_pull_request" in str(caught.value)
        assert "UnguardedMerge" in str(caught.value)

    def test_an_adapter_whose_push_with_a_lease_skips_the_guard_fails_naming_it(self, git_config: GitConfig) -> None:
        unguarded = type(
            "UnguardedLeasePush",
            (FakeGitHost,),
            {
                "push_branch": lambda self, branch, lease=None: (
                    self._push_branch(branch) if lease else GitHostAdapter.push_branch(self, branch)
                )
            },
        )

        with pytest.raises(AssertionError) as caught:
            GitHostContract().check_reserved(unguarded, git_config)

        assert "push_branch with a lease" in str(caught.value)
        assert "UnguardedLeasePush" in str(caught.value)

    @pytest.mark.parametrize("operation", ["review_comments", "reply_to_comment"])
    def test_an_adapter_lacking_review_comments_that_does_not_degrade_fails_naming_the_operation(
        self, operation: str, git_config: GitConfig, harness_config: HarnessConfig
    ) -> None:
        silent = type("SilentReviews", (LimitedGitHost,), {operation: lambda self, *arguments: []})

        with pytest.raises(AssertionError) as caught:
            GitHostContract().check_degradations(silent(git_config, GitCaller.PERSON), harness_config)

        assert operation in str(caught.value)
        assert "SilentReviews" in str(caught.value)
