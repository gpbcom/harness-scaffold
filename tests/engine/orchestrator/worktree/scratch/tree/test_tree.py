from __future__ import annotations

# Standard library imports
import asyncio
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.exception import (
    SEAgentWriteRefused,
    SEScratchFolderOutsideError,
    SEScratchUnavailableError,
)
from hscaffold.engine.orchestrator.worktree.scratch.home.home import ScratchHome
from hscaffold.engine.orchestrator.worktree.scratch.tree.tree import ThrowawayWorktree
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind


class TestThrowawayWorktree:
    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _listed(self, checkout: Path) -> List[Path]:
        lines = self._git(checkout, "worktree", "list", "--porcelain").splitlines()
        return [Path(line[len("worktree ") :]).resolve() for line in lines if line.startswith("worktree ")]

    def _home_folder(self, checkout: Path) -> Path:
        return checkout.parent / f".{checkout.name}-hscaffold"

    def _contents(self, checkout: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(checkout).as_posix(): path.read_bytes()
            for path in checkout.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(checkout).parts
        }

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _assert_nothing_left(self, checkout: Path) -> None:
        assert self._listed(checkout) == [checkout]
        assert list(self._home_folder(checkout).glob("scratch-*")) == []

    @pytest.fixture
    def checkout(self, tmp_path: Path) -> Path:
        root = (tmp_path / "sample répo").resolve()
        root.mkdir()
        self._git(root, "init", "--quiet")
        for name, value in (
            ("user.name", "Sample"),
            ("user.email", "sample@example.invalid"),
            ("commit.gpgsign", "false"),
            ("core.autocrlf", "false"),
        ):
            self._git(root, "config", name, value)
        self._write(root / "README.md", "# Sample\n")
        self._write(root / "qa" / "plan.md", "# Plan\n")
        self._write(root / ".gitignore", "*.log\n")
        self._git(root, "add", "--all")
        self._git(root, "commit", "--quiet", "--message", "Start")
        self._write(root / "README.md", "# Changed\n")
        self._write(root / "qa" / "plan.md", "# Changed plan\n")
        self._write(root / "notes.txt", "untracked\n")
        return root

    def test_prepare_makes_a_worktree_beside_the_checkout_with_the_uncommitted_work(self, checkout: Path) -> None:
        space = ThrowawayWorktree(checkout)
        try:
            area = asyncio.run(space.prepare())
            assert space.area == area
            assert area.kind is ScratchKind.WORKTREE
            assert area.root.parent == self._home_folder(checkout)
            assert area.root.name.startswith("scratch-")
            assert area.base_tree
            assert area.workdir == area.root
            assert area.root in self._listed(checkout)
            assert (area.workdir / "README.md").read_text(encoding="utf-8") == "# Changed\n"
            assert (area.workdir / "notes.txt").read_text(encoding="utf-8") == "untracked\n"
            assert (area.workdir / "qa" / "plan.md").read_text(encoding="utf-8") == "# Changed plan\n"
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize(
        ("project_part", "folder", "absolute"),
        [("", "qa", False), ("", "qa", True), ("qa", None, False)],
        ids=["relative-folder", "absolute-folder", "project-in-a-folder"],
    )
    def test_the_agent_works_in_the_same_folder_of_the_worktree(
        self, checkout: Path, project_part: str, folder: Optional[str], absolute: bool
    ) -> None:
        named = None
        if folder is not None:
            named = checkout / folder if absolute else Path(folder)
        space = ThrowawayWorktree(checkout / project_part, named)
        try:
            area = asyncio.run(space.prepare())
            assert area.workdir == area.root / "qa"
            assert (area.workdir / "plan.md").read_text(encoding="utf-8") == "# Changed plan\n"
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize("absolute", [False, True], ids=["parent", "absolute-elsewhere"])
    def test_a_folder_outside_the_project_is_refused(self, checkout: Path, tmp_path: Path, absolute: bool) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        space = ThrowawayWorktree(checkout, elsewhere if absolute else Path(".."))
        try:
            with pytest.raises(SEScratchFolderOutsideError):
                asyncio.run(space.prepare())
            self._assert_nothing_left(checkout)
        finally:
            asyncio.run(space.dispose())

    def test_a_folder_that_the_worktree_does_not_hold_is_unavailable(self, checkout: Path) -> None:
        self._write(checkout / "logs" / "debug.log", "noise\n")
        space = ThrowawayWorktree(checkout, Path("logs"))
        try:
            with pytest.raises(SEScratchUnavailableError):
                asyncio.run(space.prepare())
            self._assert_nothing_left(checkout)
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize(
        ("name", "text"),
        [("new.txt", "added\n"), ("README.md", "rewritten\n"), ("notes.txt", None), ("debug.log", "noise\n")],
        ids=["added", "changed", "removed", "ignored"],
    )
    def test_a_stand_in_that_writes_is_refused_and_the_project_is_unchanged(
        self, checkout: Path, name: str, text: Optional[str]
    ) -> None:
        before = self._contents(checkout)
        space = ThrowawayWorktree(checkout)
        try:
            area = asyncio.run(space.prepare())
            if text is None:
                (area.workdir / name).unlink()
            else:
                self._write(area.workdir / name, text)
            with pytest.raises(SEAgentWriteRefused) as caught:
                asyncio.run(space.verify())
            assert caught.value.paths == [name]
            assert name in caught.value.cause
            assert re.search(r"\b1\b", caught.value.cause)
            assert self._contents(checkout) == before
        finally:
            asyncio.run(space.dispose())
        assert self._contents(checkout) == before

    def test_two_changes_are_named_sorted_and_counted(self, checkout: Path) -> None:
        space = ThrowawayWorktree(checkout, Path("qa"))
        try:
            area = asyncio.run(space.prepare())
            self._write(area.workdir / "new.md", "added\n")
            self._write(area.root / "alpha.txt", "added\n")
            with pytest.raises(SEAgentWriteRefused) as caught:
                asyncio.run(space.verify())
            assert len(caught.value.paths) == 2
            assert caught.value.paths == ["alpha.txt", "qa/new.md"]
            assert "alpha.txt" in caught.value.cause
            assert re.search(r"\b2\b", caught.value.cause)
        finally:
            asyncio.run(space.dispose())

    def test_a_stand_in_that_only_reads_passes(self, checkout: Path) -> None:
        before = self._contents(checkout)
        space = ThrowawayWorktree(checkout)
        try:
            area = asyncio.run(space.prepare())
            assert (area.workdir / "README.md").read_text(encoding="utf-8") == "# Changed\n"
            asyncio.run(space.verify())
            assert self._contents(checkout) == before
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize("writes", [False, True], ids=["passed", "refused"])
    def test_dispose_removes_the_worktree_and_can_run_twice(self, checkout: Path, writes: bool) -> None:
        space = ThrowawayWorktree(checkout)
        try:
            area = asyncio.run(space.prepare())
            if writes:
                self._write(area.workdir / "new.txt", "added\n")
                with pytest.raises(SEAgentWriteRefused):
                    asyncio.run(space.verify())
            else:
                asyncio.run(space.verify())
        finally:
            asyncio.run(space.dispose())
        assert not area.root.exists()
        self._assert_nothing_left(checkout)
        asyncio.run(space.dispose())
        self._assert_nothing_left(checkout)

    def test_dispose_without_prepare_is_safe(self, checkout: Path) -> None:
        space = ThrowawayWorktree(checkout)
        asyncio.run(space.dispose())
        self._assert_nothing_left(checkout)

    def test_verify_without_prepare_is_unavailable(self, checkout: Path) -> None:
        space = ThrowawayWorktree(checkout)
        with pytest.raises(SEScratchUnavailableError):
            asyncio.run(space.verify())

    def test_a_project_that_is_not_in_git_is_unavailable_and_nothing_is_left(self, tmp_path: Path) -> None:
        parent = tmp_path / "outside"
        project = parent / "plain répo"
        project.mkdir(parents=True)
        self._write(project / "README.md", "# Plain\n")
        space = ThrowawayWorktree(project)
        try:
            with pytest.raises(SEScratchUnavailableError):
                asyncio.run(space.prepare())
        finally:
            asyncio.run(space.dispose())
        assert list(parent.iterdir()) == [project]
        assert [path.name for path in project.iterdir()] == ["README.md"]

    def test_prepare_removes_a_leftover_worktree_without_a_lock(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        leftover = asyncio.run(home.worktrees.create(home.new_task()))
        assert leftover.path.name.startswith("scratch-")
        assert leftover.path in self._listed(checkout)
        space = ThrowawayWorktree(checkout)
        try:
            area = asyncio.run(space.prepare())
            assert area.root != leftover.path
            assert not leftover.path.exists()
            assert leftover.path not in self._listed(checkout)
        finally:
            asyncio.run(space.dispose())
        self._assert_nothing_left(checkout)
