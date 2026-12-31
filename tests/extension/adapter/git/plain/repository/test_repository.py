from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.repository.repository import PlainRepository
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)
from tests.extension.adapter.git.helpers import Pair, git


class TestPlainRepository:
    def test_the_remote_is_origin_when_it_is_listed(self, pair: Pair) -> None:
        git(pair.clone, "remote", "add", "alpha", str(pair.origin))

        assert asyncio.run(PlainRepository(pair.clone).remote()) == "origin"

    def test_the_remote_is_the_first_name_in_sorted_order_when_origin_is_missing(self, pair: Pair) -> None:
        git(pair.clone, "remote", "rename", "origin", "zeta")
        git(pair.clone, "remote", "add", "beta", str(pair.origin))

        assert asyncio.run(PlainRepository(pair.clone).remote()) == "beta"

    def test_there_is_no_remote_in_a_repository_without_one(self, lonely: Path) -> None:
        assert asyncio.run(PlainRepository(lonely).remote()) is None

    def test_the_remote_of_a_folder_that_is_no_repository_is_not_found(self, not_a_repository: Path) -> None:
        with pytest.raises(SEGitHostNotFoundError) as caught:
            asyncio.run(PlainRepository(not_a_repository).remote())

        assert caught.value.operation == "remote"

    @pytest.mark.parametrize("name", ["main", "develop", "origin/main", "origin/develop"])
    def test_a_known_ref_exists(self, pair: Pair, name: str) -> None:
        assert asyncio.run(PlainRepository(pair.clone).has_ref(name)) is True

    def test_an_unknown_ref_does_not_exist(self, pair: Pair) -> None:
        assert asyncio.run(PlainRepository(pair.clone).has_ref("origin/nothing")) is False

    def test_the_commit_of_a_ref_is_its_full_hash(self, pair: Pair) -> None:
        expected = git(pair.clone, "rev-parse", "main")

        found = asyncio.run(PlainRepository(pair.clone).commit_of("main"))

        assert found == expected
        assert len(found) == len(expected) >= 40

    def test_the_commit_of_an_unknown_ref_is_not_found(self, pair: Pair) -> None:
        with pytest.raises(SEGitHostNotFoundError) as caught:
            asyncio.run(PlainRepository(pair.clone).commit_of("nothing"))

        assert caught.value.operation == "commit_of"

    def test_local_branches_are_sorted_by_name_with_their_commits(self, pair: Pair) -> None:
        git(pair.clone, "branch", "alpha")
        commit = git(pair.clone, "rev-parse", "main")

        found = asyncio.run(PlainRepository(pair.clone).branches())

        assert found == [
            GitBranch(name="alpha", commit=commit),
            GitBranch(name="develop", commit=commit),
            GitBranch(name="main", commit=commit),
        ]

    def test_the_branches_of_a_remote_are_the_heads_of_the_bare_repository(self, pair: Pair) -> None:
        commit = git(pair.clone, "rev-parse", "main")
        git(pair.clone, "branch", "local-only")

        found = asyncio.run(PlainRepository(pair.clone).branches("origin"))

        assert found == [GitBranch(name="develop", commit=commit), GitBranch(name="main", commit=commit)]

    def test_the_branches_of_a_remote_that_is_missing_are_unreachable(self, pair: Pair, tmp_path: Path) -> None:
        git(pair.clone, "remote", "set-url", "origin", str(tmp_path / "missing-folder"))

        with pytest.raises(SEGitHostUnreachableError) as caught:
            asyncio.run(PlainRepository(pair.clone).branches("origin"))

        assert caught.value.operation == "list_branches"

    def test_a_push_puts_the_branch_in_the_bare_repository_and_sets_its_upstream(self, pair: Pair) -> None:
        git(pair.clone, "switch", "-q", "-c", "feature/x")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "work")
        commit = git(pair.clone, "rev-parse", "HEAD")

        pushed = asyncio.run(PlainRepository(pair.clone).push("feature/x", "origin"))

        assert pushed == GitBranch(name="feature/x", commit=commit)
        assert git(pair.origin, "--git-dir", str(pair.origin), "rev-parse", "feature/x") == commit
        assert git(pair.clone, "rev-parse", "--abbrev-ref", "feature/x@{upstream}") == "origin/feature/x"

    def test_a_rejected_push_is_refused_with_the_first_error_line_of_git(self, pair: Pair) -> None:
        git(pair.clone, "switch", "-q", "-c", "feature/x")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "first work")
        git(pair.clone, "push", "-q", "origin", "feature/x")
        git(pair.clone, "reset", "-q", "--hard", "main")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "other work")

        with pytest.raises(SEGitHostRefusedError) as caught:
            asyncio.run(PlainRepository(pair.clone).push("feature/x", "origin"))

        assert caught.value.adapter_id == "plain"
        assert caught.value.operation == "push_branch"
        assert "rejected" in str(caught.value)

    def test_a_delete_removes_the_branch_from_the_bare_repository(self, pair: Pair) -> None:
        git(pair.clone, "push", "-q", "origin", "develop:feature/x")

        asyncio.run(PlainRepository(pair.clone).delete("feature/x", "origin"))

        heads = git(pair.origin, "--git-dir", str(pair.origin), "branch", "--list")
        assert "feature/x" not in heads
        assert "develop" in heads

    def test_deleting_a_branch_the_remote_does_not_have_is_refused(self, pair: Pair) -> None:
        with pytest.raises(SEGitHostRefusedError) as caught:
            asyncio.run(PlainRepository(pair.clone).delete("nothing", "origin"))

        assert caught.value.adapter_id == "plain"
        assert caught.value.operation == "delete_branch"

    def test_push_and_branches_run_inside_an_already_running_event_loop(self, pair: Pair) -> None:
        git(pair.clone, "switch", "-q", "-c", "feature/x")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "work")
        commit = git(pair.clone, "rev-parse", "HEAD")

        async def push_then_list() -> Tuple[GitBranch, List[GitBranch]]:
            repository = PlainRepository(pair.clone)
            pushed = await repository.push("feature/x", "origin")
            return pushed, await repository.branches("origin")

        pushed, listed = asyncio.run(push_then_list())

        assert pushed == GitBranch(name="feature/x", commit=commit)
        assert pushed in listed

    @pytest.mark.parametrize(
        "spelling",
        ["refs/heads/main", "heads/main", "refs/heads/develop", "feature/x:develop", "HEAD", "+feature/x", "main:main"],
    )
    def test_another_spelling_of_a_long_lived_branch_never_changes_it_on_push(self, pair: Pair, spelling: str) -> None:
        git(pair.clone, "switch", "-q", "develop")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "work")
        before = git(pair.origin, "--git-dir", str(pair.origin), "for-each-ref", "refs/heads")

        with pytest.raises(SEGitHostRefusedError):
            asyncio.run(PlainRepository(pair.clone).push(spelling, "origin"))

        assert git(pair.origin, "--git-dir", str(pair.origin), "for-each-ref", "refs/heads") == before

    @pytest.mark.parametrize("spelling", ["refs/heads/main", "heads/main", "refs/heads/develop", "main:main", "+main"])
    def test_another_spelling_of_a_long_lived_branch_never_changes_it_on_delete(
        self, pair: Pair, spelling: str
    ) -> None:
        before = git(pair.origin, "--git-dir", str(pair.origin), "for-each-ref", "refs/heads")

        with pytest.raises(SEGitHostRefusedError):
            asyncio.run(PlainRepository(pair.clone).delete(spelling, "origin"))

        assert git(pair.origin, "--git-dir", str(pair.origin), "for-each-ref", "refs/heads") == before

    def test_a_branch_is_not_an_ancestor_of_develop_before_it_is_merged(self, pair: Pair) -> None:
        git(pair.clone, "switch", "-q", "-c", "feature/x", "develop")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "work")

        assert asyncio.run(PlainRepository(pair.clone).is_ancestor("feature/x", "develop")) is False

    @pytest.mark.parametrize("merge_flag", ["--no-ff", "--ff"])
    def test_a_branch_is_an_ancestor_of_develop_once_it_is_merged(self, pair: Pair, merge_flag: str) -> None:
        git(pair.clone, "switch", "-q", "-c", "feature/x", "develop")
        git(pair.clone, "commit", "-q", "--allow-empty", "-m", "work")
        git(pair.clone, "switch", "-q", "develop")
        git(pair.clone, "merge", "-q", merge_flag, "-m", "merge", "feature/x")

        assert asyncio.run(PlainRepository(pair.clone).is_ancestor("feature/x", "develop")) is True

    def test_the_ancestry_of_an_unknown_ref_is_not_found(self, pair: Pair) -> None:
        with pytest.raises(SEGitHostNotFoundError) as caught:
            asyncio.run(PlainRepository(pair.clone).is_ancestor("nothing", "develop"))

        assert caught.value.operation == "is_merged"

    @pytest.mark.parametrize(
        ("method", "arguments"),
        [
            ("remote", ()),
            ("has_ref", ("main",)),
            ("commit_of", ("main",)),
            ("branches", ()),
            ("push", ("main", "origin")),
            ("delete", ("main", "origin")),
            ("is_ancestor", ("main", "develop")),
        ],
    )
    def test_a_missing_git_executable_is_unreachable_on_any_call(
        self, pair: Pair, method: str, arguments: Tuple[str, ...]
    ) -> None:
        repository = PlainRepository(pair.clone, executable="no-such-git-xyz")

        with pytest.raises(SEGitHostUnreachableError):
            asyncio.run(getattr(repository, method)(*arguments))
