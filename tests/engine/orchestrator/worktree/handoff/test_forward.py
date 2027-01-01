from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult

TICKET = "T9.99"
APP = "src/app.py"
TEST = "tests/test_app.py"
README = "README.md"


class TestHandoffForward:
    def listed(self, entries: List[ListEntry]) -> Dict[str, List[str]]:
        return {entry.key: entry.values for entry in entries}

    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def _git(self, repository: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=repository, capture_output=True, text=True, check=True, encoding="utf-8"
        )
        return done.stdout

    def _commit(self, repository: Path, files: Dict[str, str]) -> None:
        for name, text in files.items():
            (repository / name).write_text(text, encoding="utf-8")
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", "More files")

    def _read(self, repository: Path, name: str) -> str:
        return (repository / name).read_text(encoding="utf-8")

    def _hand_off(self, repository: Path, task: str, changes: Dict[str, Optional[str]]) -> None:
        worktree = asyncio.run(WorktreeFolder(repository, TICKET).create(task))
        for name, text in changes.items():
            target = worktree.path / name
            if text is None:
                target.unlink()
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

    def _integrate(
        self,
        repository: Path,
        tasks: List[str],
        ownership: Dict[str, List[str]],
        protected: Optional[List[str]] = None,
    ) -> IntegrationResult:
        return asyncio.run(HandoffFile(repository, TICKET).integrate(tasks, ownership, protected))

    def _is_pending(self, repository: Path, task: str) -> bool:
        handoffs = HandoffFile(repository, TICKET)
        patch = asyncio.run(handoffs.patch_path(task))
        record = asyncio.run(handoffs.record_path(task))
        return patch.exists() or record.exists()

    def test_the_other_tasks_file_is_forwarded_and_the_rest_is_applied(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            before = self._read(sample_repository, TEST)
            self._hand_off(sample_repository, "K01", {APP: "VALUE = 1\n", TEST: "FORWARDED = 2\n"})
            result = self._integrate(sample_repository, ["K01"], {"K01": [APP], "K02": [TEST]})
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            assert self.listed(result.appended) == {}
            assert self._read(sample_repository, APP) == "VALUE = 1\n"
            assert self._read(sample_repository, TEST) == before
            [change] = result.forwarded
            assert (change.task, change.owner, change.file) == ("K01", "K02", TEST)
            assert change.diff.startswith(f"diff --git a/{TEST} b/{TEST}")
            assert "+FORWARDED = 2" in change.diff
            assert "VALUE = 1" not in change.diff
            assert not self._is_pending(sample_repository, "K01")
        finally:
            asyncio.run(folder.remove_all())

    def test_a_hand_off_of_only_another_tasks_file_applies_nothing_and_is_integrated(
        self, sample_repository: Path
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {TEST: "FORWARDED = 2\n"})
            result = self._integrate(sample_repository, ["K01"], {"K01": [APP], "K02": [TEST]})
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            assert [(change.owner, change.file) for change in result.forwarded] == [("K02", TEST)]
            assert self._git(sample_repository, "status", "--porcelain") == ""
            assert not self._is_pending(sample_repository, "K01")
        finally:
            asyncio.run(folder.remove_all())

    def test_the_deletion_of_another_tasks_file_is_forwarded_and_the_file_stays(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            before = self._read(sample_repository, TEST)
            self._hand_off(sample_repository, "K01", {APP: "VALUE = 1\n", TEST: None})
            result = self._integrate(sample_repository, ["K01"], {"K01": [APP], "K02": [TEST]})
            assert result.integrated == ["K01"]
            assert [(change.owner, change.file) for change in result.forwarded] == [("K02", TEST)]
            assert "deleted file mode" in result.forwarded[0].diff
            assert self._read(sample_repository, TEST) == before
            assert self._read(sample_repository, APP) == "VALUE = 1\n"
        finally:
            asyncio.run(folder.remove_all())

    @pytest.mark.parametrize(
        ("own", "other"),
        [
            ("tests/data1.py", "tests/data[1].py"),
            ("tests/plain.py", "tests/a b.py"),
            ("tests/plain.py", "tests/été.py"),
        ],
    )
    def test_a_forwarded_file_with_special_characters_is_the_only_one_left_out(
        self, sample_repository: Path, own: str, other: str
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._commit(sample_repository, {own: "OWN = 0\n", other: "OTHER = 0\n"})
            self._hand_off(sample_repository, "K01", {own: "OWN = 1\n", other: "OTHER = 1\n"})
            result = self._integrate(sample_repository, ["K01"], {"K01": [own], "K02": [other]})
            assert result.integrated == ["K01"]
            assert self._read(sample_repository, own) == "OWN = 1\n"
            assert self._read(sample_repository, other) == "OTHER = 0\n"
            [change] = result.forwarded
            assert (change.owner, change.file) == ("K02", other)
            assert "+OTHER = 1" in change.diff
            assert "OWN = 1" not in change.diff
        finally:
            asyncio.run(folder.remove_all())

    @pytest.mark.parametrize(
        ("name", "text"),
        [("docs/note.md", "note\n"), (README, "# Changed\n")],
        ids=["a-new-file-no-task-owns", "an-existing-file-no-task-owns"],
    )
    def test_a_file_no_task_owns_refuses_the_whole_hand_off_and_forwards_nothing(
        self, sample_repository: Path, name: str, text: str
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {APP: "VALUE = 1\n", TEST: "FORWARDED = 2\n", name: text})
            result = self._integrate(sample_repository, ["K01"], {"K01": [APP], "K02": [TEST]})
            assert self.listed(result.refused) == {"K01": [name]}
            assert result.integrated == []
            assert result.forwarded == []
            assert self._git(sample_repository, "status", "--porcelain") == ""
            assert self._is_pending(sample_repository, "K01")
        finally:
            asyncio.run(folder.remove_all())

    def test_a_removed_protected_path_is_refused_before_anything_is_forwarded(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {APP: "VALUE = 1\n", README: "# Changed\n", TEST: None})
            ownership = {"K01": [APP], "K02": [TEST], "K03": [README]}
            result = self._integrate(sample_repository, ["K01"], ownership, [TEST])
            assert self.listed(result.refused) == {"K01": [TEST]}
            assert result.integrated == []
            assert result.forwarded == []
            assert self._git(sample_repository, "status", "--porcelain") == ""
            assert self._is_pending(sample_repository, "K01")
        finally:
            asyncio.run(folder.remove_all())

    def test_forwarded_changes_come_in_task_order_then_patch_order(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {TEST: "FIRST = 1\n", README: "# First\n"})
            self._hand_off(sample_repository, "K02", {APP: "SECOND = 2\n", README: "# Second\n"})
            ownership = {"K01": ["src/one.py"], "K02": ["src/two.py"], "K03": [README, APP, TEST]}
            result = self._integrate(sample_repository, ["K02", "K01"], ownership)
            assert result.integrated == ["K02", "K01"]
            assert [(change.task, change.file) for change in result.forwarded] == [
                ("K02", README),
                ("K02", APP),
                ("K01", README),
                ("K01", TEST),
            ]
        finally:
            asyncio.run(folder.remove_all())

    def test_the_owners_of_a_conflict_never_include_a_forwarded_file(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {APP: "VALUE = 1\n"})
            self._hand_off(sample_repository, "K02", {APP: "VALUE = 2\n", README: "# Changed\n"})
            ownership = {"K01": [APP], "K02": [APP], "K03": [README]}
            result = self._integrate(sample_repository, ["K01", "K02"], ownership)
            assert result.conflict_task == "K02"
            assert self.texts(result.conflict_owners) == {APP: "K01"}
            assert all(change.file not in self.texts(result.conflict_owners) for change in result.forwarded)
            assert self._read(sample_repository, README) == "# Sample\n"
        finally:
            asyncio.run(folder.remove_all())
