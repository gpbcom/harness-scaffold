from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.done.check.tree.tree import DoneTree


def git(cwd: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8")
    return done.stdout


def push_from_another_clone(repository: Path, files: Dict[str, Optional[str]]) -> None:
    origin = git(repository, "remote", "get-url", "origin").strip()
    clone = repository.parent / "another-clone"
    git(repository.parent, "clone", "-q", "-b", "develop", origin, str(clone))
    git(clone, "config", "user.name", "Other Author")
    git(clone, "config", "user.email", "other@example.com")
    for name, text in files.items():
        if text is None:
            (clone / name).unlink()
        else:
            (clone / name).write_text(text, encoding="utf-8")
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "Develop moves on")
    git(clone, "push", "-q", "origin", "develop")


def listed(checkout: Path) -> List[Path]:
    text = git(checkout, "worktree", "list", "--porcelain")
    return [Path(line[len("worktree ") :]).resolve() for line in text.splitlines() if line.startswith("worktree ")]


def state_of(checkout: Path) -> List[str]:
    return [
        git(checkout, "rev-parse", "HEAD"),
        git(checkout, "diff", "--cached"),
        git(checkout, "status", "--porcelain"),
        git(checkout, "log", "--all", "--format=%H"),
    ]


class TestDoneTree:
    def test_the_tree_shows_a_changed_a_new_and_a_deleted_own_file(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Changed\n", encoding="utf-8")
        (repository / "notes é.txt").write_text("new\n", encoding="utf-8")
        (repository / "tests" / "test_app.py").unlink()
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["tests/test_app.py", "notes é.txt", "README.md"]))
            assert (tree.path / "README.md").read_text(encoding="utf-8") == "# Changed\n"
            assert (tree.path / "notes é.txt").read_text(encoding="utf-8") == "new\n"
            assert not (tree.path / "tests" / "test_app.py").exists()
            assert tree.changed == ["README.md", "notes é.txt", "tests/test_app.py"]
        finally:
            asyncio.run(tree.remove())

    def test_another_tickets_files_are_not_in_the_tree(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        (repository / "src" / "app.py").write_text("print('theirs')\n", encoding="utf-8")
        (repository / "theirs.txt").write_text("untracked\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert (tree.path / "src" / "app.py").read_text(encoding="utf-8") == "print('app')\n"
            assert not (tree.path / "theirs.txt").exists()
            assert tree.changed == ["README.md"]
        finally:
            asyncio.run(tree.remove())

    def test_a_folder_entry_takes_every_file_below_it_but_the_ignored_ones(self, repository: Path) -> None:
        (repository / ".gitignore").write_text("*.log\n", encoding="utf-8")
        (repository / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        (repository / "src" / "extra.py").write_text("extra\n", encoding="utf-8")
        (repository / "src" / "debug.log").write_text("noise\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["src/"]))
            assert tree.changed == ["src/app.py", "src/extra.py"]
            assert (tree.path / "src" / "extra.py").exists()
            assert not (tree.path / "src" / "debug.log").exists()
        finally:
            asyncio.run(tree.remove())

    def test_develop_moved_on_origin_in_another_file_is_in_the_tree_too(self, repository: Path) -> None:
        push_from_another_clone(repository, {"docs.md": "from develop\n"})
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert tree.base == "origin/develop"
            assert tree.conflicts == []
            assert (tree.path / "docs.md").read_text(encoding="utf-8") == "from develop\n"
            assert (tree.path / "README.md").read_text(encoding="utf-8") == "# Mine\n"
        finally:
            asyncio.run(tree.remove())

    @pytest.mark.parametrize(
        "develop_change",
        [{"src/app.py": "print('develop')\n"}, {"src/app.py": None}],
        ids=["changed-by-both", "deleted-by-develop"],
    )
    def test_a_conflict_with_develop_is_named_and_raises_nothing(
        self, repository: Path, develop_change: Dict[str, Optional[str]]
    ) -> None:
        push_from_another_clone(repository, develop_change)
        (repository / "src" / "app.py").write_text("print('ticket')\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["src/app.py"]))
            assert tree.conflicts == ["src/app.py"]
        finally:
            asyncio.run(tree.remove())

    def test_without_a_remote_there_is_no_base_and_the_own_files_sit_on_head(self, repository: Path) -> None:
        git(repository, "remote", "remove", "origin")
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert tree.base is None
            assert tree.reason != ""
            assert tree.conflicts == []
            assert tree.changed == ["README.md"]
            assert (tree.path / "README.md").read_text(encoding="utf-8") == "# Mine\n"
            assert (tree.path / "src" / "app.py").exists()
        finally:
            asyncio.run(tree.remove())

    def test_the_main_checkout_is_left_as_it_was(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        (repository / "untracked.txt").write_text("x\n", encoding="utf-8")
        before = state_of(repository)
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md", "untracked.txt"]))
            assert state_of(repository) == before
        finally:
            asyncio.run(tree.remove())
        assert state_of(repository) == before

    def test_remove_leaves_no_folder_and_only_the_main_checkout_is_listed(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        asyncio.run(tree.build(["README.md"]))
        assert tree.path.exists()
        asyncio.run(tree.remove())
        assert not tree.path.exists()
        assert listed(repository) == [repository.resolve()]

    def test_remove_twice_or_before_any_build_does_nothing(self, repository: Path) -> None:
        tree = DoneTree(repository, "T5.08", "develop")
        asyncio.run(tree.remove())
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        asyncio.run(tree.build(["README.md"]))
        asyncio.run(tree.remove())
        asyncio.run(tree.remove())
        assert not tree.path.exists()
        assert listed(repository) == [repository.resolve()]

    def test_a_tree_left_by_a_killed_run_is_replaced_by_the_next_build(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        killed = DoneTree(repository, "T5.08", "develop")
        asyncio.run(killed.build(["README.md"]))
        (killed.path / "leftover.txt").write_text("stale\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert not (tree.path / "leftover.txt").exists()
            assert (tree.path / "README.md").read_text(encoding="utf-8") == "# Mine\n"
            assert listed(repository).count(tree.path.resolve()) == 1
        finally:
            asyncio.run(tree.remove())

    def test_a_failure_of_git_raises_and_leaves_no_partial_tree(self, repository: Path) -> None:
        broken = DoneTree(repository / "missing folder", "T5.08", "develop")
        with pytest.raises(SEGitError):
            asyncio.run(broken.build(["README.md"]))
        assert not broken.path.exists()

    def test_the_tree_is_below_the_worktree_folder_beside_the_checkout(self, repository: Path) -> None:
        tree = DoneTree(repository, "T5.08", "develop")
        folder = WorktreeFolder(repository, "T5.08")
        assert tree.path == folder.worktree_path(DoneTree.TASK)
        assert tree.path.parent == folder.path
        assert folder.path.parent == repository.parent
        assert repository.resolve() not in tree.path.resolve().parents

    def test_everything_is_empty_before_build(self, repository: Path) -> None:
        tree = DoneTree(repository, "T5.08", "develop")
        assert (tree.base, tree.reason, tree.conflicts, tree.changed) == (None, "", [], [])
