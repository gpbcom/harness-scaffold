from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffMissingError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus

TICKET = "T9.99"


class TestIntegration:
    def listed(self, entries: List[ListEntry]) -> Dict[str, List[str]]:
        return {entry.key: entry.values for entry in entries}

    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def _git(self, repository: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=repository, capture_output=True, text=True, check=True, encoding="utf-8"
        )
        return done.stdout

    def _hand_off(self, repository: Path, task: str, changes: Dict[str, str]) -> None:
        worktree = asyncio.run(WorktreeFolder(repository, TICKET).create(task))
        for name, text in changes.items():
            target = worktree.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

    def _integration(self, repository: Path) -> HandoffFile:
        return HandoffFile(repository, TICKET)

    def _commit_count(self, repository: Path) -> int:
        return int(self._git(repository, "rev-list", "--count", "HEAD").strip())

    def test_two_workers_are_integrated_in_task_order_without_a_commit(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            before = self._commit_count(sample_repository)
            self._hand_off(sample_repository, "K01", {"src/app.py": "VALUE = 1\n"})
            self._hand_off(sample_repository, "K02", {"tests/test_app.py": "def test_it():\n    assert True\n"})
            ownership = {"K01": ["src/app.py"], "K02": ["tests/test_app.py"]}
            result = asyncio.run(self._integration(sample_repository).integrate(["K01", "K02"], ownership))
            assert result.integrated == ["K01", "K02"]
            assert (sample_repository / "src/app.py").read_text(encoding="utf-8") == "VALUE = 1\n"
            assert "assert True" in (sample_repository / "tests/test_app.py").read_text(encoding="utf-8")
            assert self._commit_count(sample_repository) == before
            assert self._git(sample_repository, "diff", "--cached") == ""
            handoffs = HandoffFile(sample_repository, TICKET)
            assert not asyncio.run(handoffs.patch_path("K01")).exists()
            assert not asyncio.run(handoffs.patch_path("K02")).exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_hand_off_outside_its_task_is_refused_and_the_next_task_goes_on(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            readme = (sample_repository / "README.md").read_text(encoding="utf-8")
            self._hand_off(sample_repository, "K01", {"README.md": readme + "changed\n"})
            self._hand_off(sample_repository, "K02", {"tests/test_app.py": "X = 2\n"})
            ownership = {"K01": ["src/app.py"], "K02": ["tests/test_app.py"]}
            result = asyncio.run(self._integration(sample_repository).integrate(["K01", "K02"], ownership))
            assert self.listed(result.refused) == {"K01": ["README.md"]}
            assert result.integrated == ["K02"]
            assert (sample_repository / "README.md").read_text(encoding="utf-8") == readme
            assert asyncio.run(HandoffFile(sample_repository, TICKET).patch_path("K01")).exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_new_file_beside_an_owned_file_is_integrated_and_listed_as_appended(
        self, sample_repository: Path
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"src/helper.py": "HELPER = 1\n"})
            ownership = {"K01": ["src/app.py"], "K02": ["tests/test_app.py"]}
            result = asyncio.run(self._integration(sample_repository).integrate(["K01"], ownership))
            assert result.integrated == ["K01"]
            assert self.listed(result.appended)["K01"] == ["src/helper.py"]
            assert (sample_repository / "src/helper.py").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_new_file_in_a_folder_the_task_owns_nothing_of_is_refused(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"docs/note.md": "note\n"})
            ownership = {"K01": ["src/app.py"]}
            result = asyncio.run(self._integration(sample_repository).integrate(["K01"], ownership))
            assert self.listed(result.refused) == {"K01": ["docs/note.md"]}
            assert result.integrated == []
            assert not (sample_repository / "docs/note.md").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_conflict_stops_the_wave_and_reports_the_owners(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            before = self._commit_count(sample_repository)
            self._hand_off(sample_repository, "K01", {"src/app.py": "VALUE = 1\n"})
            self._hand_off(sample_repository, "K02", {"src/app.py": "VALUE = 2\n"})
            self._hand_off(sample_repository, "K03", {"tests/test_app.py": "Y = 3\n"})
            ownership = {"K01": ["src/app.py"], "K02": ["src/app.py"], "K03": ["tests/test_app.py"]}
            result = asyncio.run(self._integration(sample_repository).integrate(["K01", "K02", "K03"], ownership))
            assert result.integrated == ["K01"]
            assert result.conflict_task == "K02"
            assert self.texts(result.conflict_owners) == {"src/app.py": "K01"}
            assert result.pending == ["K03"]
            assert result.stopped is True
            assert asyncio.run(HandoffFile(sample_repository, TICKET).patch_path("K02")).exists()
            assert self._commit_count(sample_repository) == before
        finally:
            asyncio.run(folder.remove_all())

    def test_a_task_without_a_saved_hand_off_is_refused(self, sample_repository: Path) -> None:
        with pytest.raises(SEHandoffMissingError):
            asyncio.run(self._integration(sample_repository).integrate(["K01"], {"K01": ["src/app.py"]}))

    def test_an_empty_patch_is_integrated_with_nothing_applied(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {})
            result = asyncio.run(self._integration(sample_repository).integrate(["K01"], {"K01": ["src/app.py"]}))
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            assert self._git(sample_repository, "status", "--porcelain") == ""
        finally:
            asyncio.run(folder.remove_all())
