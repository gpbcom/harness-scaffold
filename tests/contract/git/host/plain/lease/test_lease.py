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
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostReservedError


@pytest.mark.usefixtures("offline")
class TestPlainLease:
    @pytest.fixture
    def published(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> str:
        git(clone, "switch", "--create", "feature/one")
        commit(clone, "first work")
        head = commit(clone, "second work")
        asyncio.run(make_adapter(clone).push_branch("feature/one"))
        return head

    def test_a_matching_lease_pushes_the_new_commits(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        published: str,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        head = commit(clone, "a fix")

        pushed = asyncio.run(make_adapter(clone).push_branch("feature/one", lease=published))

        assert pushed == GitBranch(name="feature/one", commit=head)
        assert git(bare, "rev-parse", "refs/heads/feature/one") == head

    def test_a_remote_that_moved_since_the_lease_is_refused_and_left_as_it_is(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        tmp_path: Path,
        clone: Path,
        bare: Path,
        published: str,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        other = tmp_path / "other"
        git(tmp_path, "clone", str(bare), str(other))
        git(other, "switch", "feature/one")
        theirs = commit(other, "work of someone else")
        git(other, "push", "origin", "feature/one")
        commit(clone, "a fix")

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(make_adapter(clone).push_branch("feature/one", lease=published))

        assert raised.value.adapter_id == "plain"
        assert raised.value.operation == "push_branch"
        assert "moved" in raised.value.cause
        assert git(bare, "rev-parse", "refs/heads/feature/one") == theirs

    def test_a_rewritten_branch_is_refused_and_nothing_is_pushed(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        published: str,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "reset", "--hard", "HEAD~1")
        commit(clone, "other work")

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(make_adapter(clone).push_branch("feature/one", lease=published))

        assert raised.value.operation == "push_branch"
        assert "rewrite" in raised.value.cause
        assert git(bare, "rev-parse", "refs/heads/feature/one") == published

    def test_a_lease_push_with_no_remote_degrades_as_a_push_without_one_does(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        lonely: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(lonely, "switch", "--create", "feature/one")
        head = commit(lonely, "work on one")
        adapter = make_adapter(lonely)

        answer = asyncio.run(adapter.push_branch("feature/one", lease=head))

        assert isinstance(answer, Degradation)
        assert answer.operation == "push_branch"
        assert answer.reason == PlainGitAdapter.NO_REMOTE
        assert answer.instead == PlainGitAdapter.ADD_REMOTE
        assert answer.off is False
        assert answer == asyncio.run(adapter.push_branch("feature/one"))

    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_a_long_lived_branch_is_refused_even_with_a_matching_lease(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
        branch: str,
    ) -> None:
        published = git(bare, "rev-parse", f"refs/heads/{branch}")
        git(clone, "switch", branch)
        commit(clone, "work on a long-lived branch")

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(make_adapter(clone).push_branch(branch, lease=published))

        assert git(bare, "rev-parse", f"refs/heads/{branch}") == published
