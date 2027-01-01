from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence

import pytest

from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus

TICKET = "T9.99"


class TestHandoffTestsFirst:
    def listed(self, entries: List[ListEntry]) -> Dict[str, List[str]]:
        return {entry.key: entry.values for entry in entries}

    def _hand_off(self, repository: Path, task: str, change: Callable[[Path], None]) -> None:
        worktree = asyncio.run(WorktreeFolder(repository, TICKET).create(task))
        change(worktree.path)
        asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

    def _delete(self, root: Path) -> None:
        (root / "tests/test_app.py").unlink()

    def _rename(self, root: Path) -> None:
        (root / "tests/test_app.py").rename(root / "tests/test_renamed.py")

    def _edit(self, root: Path) -> None:
        (root / "tests/test_app.py").write_text("def test_app() -> None:\n    assert 1\n", encoding="utf-8")
        (root / "tests/test_more.py").write_text("X = 1\n", encoding="utf-8")

    def _add(self, root: Path) -> None:
        (root / "src/new.py").write_text("N = 1\n", encoding="utf-8")

    @pytest.mark.parametrize("change_name", ["_delete", "_rename"])
    def test_a_patch_that_deletes_or_renames_a_test_written_first_is_refused(
        self, sample_repository: Path, change_name: str
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", getattr(self, change_name))
            self._hand_off(sample_repository, "K02", self._add)
            ownership = {"K01": ["tests"], "K02": ["src"]}
            handoffs = HandoffFile(sample_repository, TICKET)
            result = asyncio.run(handoffs.integrate(["K01", "K02"], ownership, protected=["tests/test_app.py"]))
            assert self.listed(result.refused) == {"K01": ["tests/test_app.py"]}
            assert result.integrated == ["K02"]
            assert (sample_repository / "tests/test_app.py").exists()
            assert not (sample_repository / "tests/test_renamed.py").exists()
            assert asyncio.run(handoffs.patch_path("K01")).exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_protected_glob_covers_the_tests_it_matches(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", self._delete)
            result = asyncio.run(
                HandoffFile(sample_repository, TICKET).integrate(["K01"], {"K01": ["tests"]}, protected=["tests/**"])
            )
            assert self.listed(result.refused) == {"K01": ["tests/test_app.py"]}
            assert (sample_repository / "tests/test_app.py").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_patch_that_only_changes_or_adds_other_files_passes(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", self._edit)
            result = asyncio.run(
                HandoffFile(sample_repository, TICKET).integrate(
                    ["K01"], {"K01": ["tests"]}, protected=["tests/test_app.py", "tests/other.py"]
                )
            )
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            assert (sample_repository / "tests/test_more.py").exists()
        finally:
            asyncio.run(folder.remove_all())

    @pytest.mark.parametrize("protected", [None, []])
    def test_without_protected_tests_the_result_is_unchanged(
        self, sample_repository: Path, protected: Optional[Sequence[str]]
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", self._delete)
            result = asyncio.run(
                HandoffFile(sample_repository, TICKET).integrate(["K01"], {"K01": ["tests"]}, protected=protected)
            )
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            assert not (sample_repository / "tests/test_app.py").exists()
        finally:
            asyncio.run(folder.remove_all())
