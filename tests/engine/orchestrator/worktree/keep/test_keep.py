from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.worktree.keep.keep import WorktreeKeep
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree

TICKET = "T9.99"
OBJECT_ID = "a" * 40


class TestWorktreeKeep:
    def _worktree(self, folder: Path, task: str) -> Worktree:
        return Worktree(
            ticket=TICKET,
            task=task,
            path=(folder / f"{TICKET}-{task}").resolve(),
            start_commit=OBJECT_ID,
            base_tree=OBJECT_ID,
        )

    def _keep(self, tmp_path: Path) -> WorktreeKeep:
        return WorktreeKeep(tmp_path / "worktrees", TICKET)

    def test_the_marker_of_a_task_sits_in_the_folder_with_the_suffix(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        assert WorktreeKeep.SUFFIX == ".kept"
        assert keep.marker("K01") == tmp_path / "worktrees" / "T9.99-K01.kept"

    def test_keep_writes_the_empty_marker_and_gives_the_worktree_path(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        worktree = self._worktree(keep.folder, "K01")
        path = keep.keep(worktree)
        assert path == worktree.path
        assert keep.marker("K01").is_file()
        assert keep.marker("K01").read_bytes() == b""

    def test_keeping_twice_is_the_same_as_keeping_once(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        worktree = self._worktree(keep.folder, "K01")
        first = keep.keep(worktree)
        second = keep.keep(worktree)
        assert first == second
        assert sorted(child.name for child in keep.folder.iterdir()) == ["T9.99-K01.kept"]

    def test_kept_lists_the_sorted_paths_whose_marker_and_folder_both_exist(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        for task in ("K03", "K01", "K02"):
            keep.keep(self._worktree(keep.folder, task))
        (keep.folder / "T9.99-K03").mkdir()
        (keep.folder / "T9.99-K01").mkdir()
        assert keep.kept() == [(keep.folder / "T9.99-K01").resolve(), (keep.folder / "T9.99-K03").resolve()]

    def test_kept_is_empty_when_nothing_is_kept(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        assert keep.kept() == []

    def test_release_removes_the_marker(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        keep.keep(self._worktree(keep.folder, "K01"))
        keep.release("K01")
        assert not keep.marker("K01").exists()

    def test_release_is_safe_when_the_marker_is_absent_or_released_twice(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        keep.release("K01")
        keep.keep(self._worktree(keep.folder, "K01"))
        keep.release("K01")
        keep.release("K01")
        assert not keep.marker("K01").exists()

    def test_is_kept_is_true_for_a_marked_worktree_folder(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        worktree = self._worktree(keep.folder, "K01")
        keep.keep(worktree)
        assert keep.is_kept(worktree.path)

    def test_is_kept_is_false_without_a_marker(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        assert not keep.is_kept((keep.folder / "T9.99-K01").resolve())

    def test_is_kept_is_false_after_the_release(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        worktree = self._worktree(keep.folder, "K01")
        keep.keep(worktree)
        keep.release("K01")
        assert not keep.is_kept(worktree.path)

    def test_is_kept_is_false_for_a_path_outside_the_folder_or_of_another_ticket(self, tmp_path: Path) -> None:
        keep = self._keep(tmp_path)
        keep.keep(self._worktree(keep.folder, "K01"))
        assert not keep.is_kept((tmp_path / "elsewhere" / "T9.99-K01").resolve())
        assert not keep.is_kept((keep.folder / "T1.01-K01").resolve())
