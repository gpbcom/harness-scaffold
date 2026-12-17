from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from tests.module.rule.hook.check.helpers import GIT_REQUIRED, a_repository, git_dir_of, write_file


@GIT_REQUIRED
class TestChange:
    def test_a_linked_worktree_gives_its_top_and_git_dir(self, tmp_path: Path) -> None:
        _, worktree = a_repository(tmp_path)
        nested = worktree / "deep"
        nested.mkdir()

        found = asyncio.run(CheckTouchedHook().worktree(nested))

        assert found == (worktree.resolve(), git_dir_of(worktree))

    def test_the_main_checkout_gives_none(self, tmp_path: Path) -> None:
        main, _ = a_repository(tmp_path)

        assert asyncio.run(CheckTouchedHook().worktree(main)) is None

    def test_a_folder_outside_git_gives_none(self, tmp_path: Path) -> None:
        outside = tmp_path / "outside"
        outside.mkdir()

        assert asyncio.run(CheckTouchedHook().worktree(outside)) is None

    def test_changed_paths_lists_modified_and_untracked_files_sorted(self, tmp_path: Path) -> None:
        _, worktree = a_repository(tmp_path)
        write_file(worktree, "tracked.txt", "changed\n")
        write_file(worktree, "new/inner/x.txt")
        write_file(worktree, "alpha.txt")

        paths = asyncio.run(CheckTouchedHook().changed_paths(worktree.resolve()))

        assert paths == ["alpha.txt", "new/inner/x.txt", "tracked.txt"]

    def test_changed_paths_leaves_out_a_deleted_file(self, tmp_path: Path) -> None:
        _, worktree = a_repository(tmp_path)
        (worktree / "gone.txt").unlink()
        write_file(worktree, "tracked.txt", "changed\n")

        paths = asyncio.run(CheckTouchedHook().changed_paths(worktree.resolve()))

        assert paths == ["tracked.txt"]
