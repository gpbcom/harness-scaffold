from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError


@pytest.mark.usefixtures("offline")
class TestPlainGitPush:
    def test_push_branch_puts_the_branch_in_the_remote_and_returns_it(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/one")
        head = commit(clone, "work on one")

        pushed = asyncio.run(make_adapter(clone).push_branch("feature/one"))

        assert pushed == GitBranch(name="feature/one", commit=head)
        assert git(bare, "rev-parse", "refs/heads/feature/one") == head

    def test_open_pull_request_answers_off_with_the_merge_instructions(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/one")
        commit(clone, "work on one")
        adapter = make_adapter(clone)
        asyncio.run(adapter.push_branch("feature/one"))

        answer = asyncio.run(adapter.open_pull_request("feature/one", "develop", "title", "body"))

        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert "no pull request" in answer.instead
        assert "git switch develop" in answer.instead
        assert "git merge --no-ff feature/one" in answer.instead

    def test_push_branch_with_no_remote_degrades_and_raises_nothing(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        lonely: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(lonely, "switch", "--create", "feature/one")
        commit(lonely, "work on one")

        answer = asyncio.run(make_adapter(lonely).push_branch("feature/one"))

        assert isinstance(answer, Degradation)
        assert answer.reason == PlainGitAdapter.NO_REMOTE
        assert answer.off is False
        assert git(lonely, "remote") == ""

    def test_a_non_fast_forward_push_is_refused(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/one")
        commit(clone, "first work")
        published = commit(clone, "second work")
        adapter = make_adapter(clone)
        asyncio.run(adapter.push_branch("feature/one"))
        git(clone, "reset", "--hard", "HEAD~1")
        commit(clone, "other work")

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(adapter.push_branch("feature/one"))

        assert raised.value.operation == "push_branch"
        assert raised.value.adapter_id == "plain"
        assert git(bare, "rev-parse", "refs/heads/feature/one") == published
