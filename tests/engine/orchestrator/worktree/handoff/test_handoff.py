from __future__ import annotations

# Standard library imports
import asyncio
import json
import subprocess
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffCommittedError,
    SEHandoffMissingError,
    SEHandoffUnreadableError,
)
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class TestHandoffFile:
    @pytest.fixture
    def worktrees(self, sample_repository: Path) -> Iterator[WorktreeFolder]:
        folder = WorktreeFolder(sample_repository, "T9.99")
        try:
            yield folder
        finally:
            asyncio.run(folder.remove_all())

    @pytest.fixture
    def worktree(self, sample_repository: Path, worktrees: WorktreeFolder) -> Worktree:
        (sample_repository / "pending-work.txt").write_text("not committed\n", encoding="utf-8")
        (sample_repository / "README.md").write_text("changed in the checkout\n", encoding="utf-8")
        return asyncio.run(worktrees.create("K01"))

    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True)
        return done.stdout.strip()

    def _edit(self, worktree: Worktree) -> None:
        (worktree.path / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        (worktree.path / "src" / "new.py").write_text("print('new')\n", encoding="utf-8")
        (worktree.path / "tests" / "test_app.py").unlink()

    def test_the_folder_is_inside_the_shared_git_directory(self, sample_repository: Path) -> None:
        folder = asyncio.run(HandoffFile(sample_repository, "T9.99").folder())
        common = (sample_repository / ".git").resolve()
        assert folder == common / "hscaffold" / "T9.99" / "pending"

    def test_the_folder_is_the_same_from_a_worktree(self, sample_repository: Path, worktree: Worktree) -> None:
        from_worktree = asyncio.run(HandoffFile(worktree.path, "T9.99").folder())
        assert from_worktree == asyncio.run(HandoffFile(sample_repository, "T9.99").folder())

    def test_save_writes_a_patch_and_a_record(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        assert asyncio.run(handoff_file.patch_path("K01")) == asyncio.run(handoff_file.folder()) / "K01.patch"
        assert asyncio.run(handoff_file.record_path("K01")) == asyncio.run(handoff_file.folder()) / "K01.json"
        assert asyncio.run(handoff_file.patch_path("K01")).is_file()
        assert asyncio.run(handoff_file.record_path("K01")).is_file()

    def test_the_patch_holds_only_the_worktree_changes(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        handoff = asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        patch = asyncio.run(handoff_file.patch_path("K01")).read_text(encoding="utf-8")
        assert "pending-work.txt" not in patch
        assert "changed in the checkout" not in patch
        assert "src/new.py" in patch
        assert handoff.files == ["src/app.py", "src/new.py", "tests/test_app.py"]
        assert handoff.base_tree == worktree.base_tree
        assert handoff.patch == "pending/K01.patch"
        assert handoff.status == HandoffStatus.DONE

    def test_the_patch_applies_to_the_main_checkout(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        self._git(sample_repository, "apply", "--check", str(asyncio.run(handoff_file.patch_path("K01"))))

    def test_save_moves_no_head_and_makes_no_commit(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        checkout_head = self._git(sample_repository, "rev-parse", "HEAD")
        worktree_head = self._git(worktree.path, "rev-parse", "HEAD")
        count = self._git(sample_repository, "rev-list", "--count", "HEAD")
        asyncio.run(HandoffFile(sample_repository, "T9.99").save(worktree, HandoffStatus.DONE))
        assert self._git(sample_repository, "rev-parse", "HEAD") == checkout_head
        assert self._git(worktree.path, "rev-parse", "HEAD") == worktree_head
        assert self._git(sample_repository, "rev-list", "--count", "HEAD") == count

    def test_a_binary_file_and_a_non_ascii_name_survive_the_patch(
        self, sample_repository: Path, worktree: Worktree
    ) -> None:
        binary = bytes(range(256)) * 4
        (worktree.path / "src" / "données é.bin").write_bytes(binary)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        handoff = asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        assert handoff.files == ["src/données é.bin"]
        self._git(sample_repository, "apply", str(asyncio.run(handoff_file.patch_path("K01"))))
        assert (sample_repository / "src" / "données é.bin").read_bytes() == binary

    def test_load_returns_the_saved_handoff(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        saved = asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE, assumptions=["Used the default."]))
        assert asyncio.run(handoff_file.load("K01")) == saved
        assert saved.assumptions == ["Used the default."]

    def test_the_record_keys_are_kebab_case(self, sample_repository: Path, worktree: Worktree) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        record = json.loads(asyncio.run(handoff_file.record_path("K01")).read_text(encoding="utf-8"))
        assert "base-tree" in record
        assert "blocked-by" in record
        assert not [key for key in record if "_" in key]

    def test_a_blocked_save_records_what_blocks_it(self, sample_repository: Path, worktree: Worktree) -> None:
        handoff_file = HandoffFile(sample_repository, "T9.99")
        blocked_by = ["tests/x.py: fix the import"]
        saved = asyncio.run(handoff_file.save(worktree, HandoffStatus.BLOCKED, blocked_by=blocked_by))
        loaded = asyncio.run(handoff_file.load("K01"))
        assert saved.status == HandoffStatus.BLOCKED
        assert loaded.status == HandoffStatus.BLOCKED
        assert loaded.blocked_by == blocked_by

    def test_a_commit_in_the_worktree_is_refused_and_writes_no_patch(
        self, sample_repository: Path, worktree: Worktree
    ) -> None:
        self._edit(worktree)
        self._git(worktree.path, "add", "-A")
        self._git(
            worktree.path,
            "-c",
            "user.name=Agent",
            "-c",
            "user.email=agent@example.com",
            "commit",
            "-m",
            "agent commit",
        )
        handoff_file = HandoffFile(sample_repository, "T9.99")
        with pytest.raises(SEHandoffCommittedError):
            asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        assert not asyncio.run(handoff_file.patch_path("K01")).exists()
        assert not asyncio.run(handoff_file.record_path("K01")).exists()

    def test_loading_an_unknown_task_is_refused(self, sample_repository: Path) -> None:
        with pytest.raises(SEHandoffMissingError):
            asyncio.run(HandoffFile(sample_repository, "T9.99").load("K42"))

    @pytest.mark.parametrize("content", ["{not json", "[]", '{"task": "K01"}'])
    def test_loading_a_corrupt_record_is_refused(self, sample_repository: Path, content: str) -> None:
        handoff_file = HandoffFile(sample_repository, "T9.99")
        asyncio.run(handoff_file.folder()).mkdir(parents=True)
        asyncio.run(handoff_file.record_path("K01")).write_text(content, encoding="utf-8")
        with pytest.raises(SEHandoffUnreadableError):
            asyncio.run(handoff_file.load("K01"))

    def test_remove_deletes_both_files_and_a_second_remove_does_nothing(
        self, sample_repository: Path, worktree: Worktree
    ) -> None:
        self._edit(worktree)
        handoff_file = HandoffFile(sample_repository, "T9.99")
        asyncio.run(handoff_file.save(worktree, HandoffStatus.DONE))
        asyncio.run(handoff_file.remove("K01"))
        assert not asyncio.run(handoff_file.patch_path("K01")).exists()
        assert not asyncio.run(handoff_file.record_path("K01")).exists()
        asyncio.run(handoff_file.remove("K01"))
