from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.module.ticket.done.check.tree.tree import DoneTree


class TestDoneTreeScratch:
    def test_the_scratch_folder_is_beside_the_tree_and_made_by_nothing_but_build(self, repository: Path) -> None:
        tree = DoneTree(repository, "T5.08", "develop")
        assert isinstance(tree.scratch, ScratchFolder)
        assert tree.scratch.path == tree.path.parent / f"{tree.path.name}{ScratchFolder.SUFFIX}"
        assert not tree.scratch.path.exists()

    def test_build_creates_the_scratch_folder_outside_the_tree(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert tree.scratch.path.is_dir()
            assert tree.path not in tree.scratch.path.parents
            assert tree.changed == ["README.md"]
        finally:
            asyncio.run(tree.remove())

    def test_remove_removes_the_scratch_folder_with_the_tree(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        asyncio.run(tree.build(["README.md"]))
        (tree.scratch.path / "nested").mkdir()
        (tree.scratch.path / "nested" / "left.txt").write_text("x\n", encoding="utf-8")
        asyncio.run(tree.remove())
        assert not tree.scratch.path.exists()
        assert not tree.path.exists()
        assert not tree.folder.path.exists()

    def test_the_next_build_empties_the_scratch_folder_of_a_killed_run(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        killed = DoneTree(repository, "T5.08", "develop")
        asyncio.run(killed.build(["README.md"]))
        (killed.scratch.path / "stale.txt").write_text("stale\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        try:
            asyncio.run(tree.build(["README.md"]))
            assert tree.scratch.path.is_dir()
            assert not (tree.scratch.path / "stale.txt").exists()
        finally:
            asyncio.run(tree.remove())

    def test_a_build_that_fails_half_way_leaves_no_scratch_folder(self, repository: Path) -> None:
        (repository / "README.md").write_text("# Mine\n", encoding="utf-8")
        tree = DoneTree(repository, "T5.08", "develop")
        (tree.folder.path / f"T5.08-{DoneTree.TASK}.patch").mkdir(parents=True)
        with pytest.raises(SEGitError):
            asyncio.run(tree.build(["README.md"]))
        assert not tree.path.exists()
        assert not tree.scratch.path.exists()
