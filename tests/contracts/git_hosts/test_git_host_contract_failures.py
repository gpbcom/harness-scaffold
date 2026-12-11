from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.git.git_host import GitHostAdapter
from hscaffold.models.config.git.git_config import GitConfig
from tests.contracts.git_hosts.fakes.fake_git_host import FakeGitHost
from tests.contracts.git_hosts.fakes.incomplete_git_host import IncompleteGitHost
from tests.contracts.git_hosts.git_host_contract import GitHostContract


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
