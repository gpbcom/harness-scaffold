from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from subprocess import run as run_process
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.choice.choice import ScratchChoice
from hscaffold.engine.orchestrator.worktree.scratch.empty.empty import EmptyFolder
from hscaffold.engine.orchestrator.worktree.scratch.tree.tree import ThrowawayWorktree
from hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated import UnisolatedFolder


class TestScratchChoice:
    def _git(self, folder: Path, *arguments: str) -> None:
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
        run_process(["git", *identity, *arguments], cwd=folder, check=True, capture_output=True)

    def _checkout(self, tmp_path: Path) -> Path:
        checkout = tmp_path / "project"
        (checkout / "qa").mkdir(parents=True)
        (checkout / "qa" / "plan.md").write_text("plan\n", encoding="utf-8")
        self._git(checkout, "init")
        self._git(checkout, "add", "--all")
        self._git(checkout, "commit", "--message", "First commit")
        return checkout

    def _plain_folder(self, tmp_path: Path) -> Path:
        folder = tmp_path / "plain"
        folder.mkdir()
        (folder / "notes.txt").write_text("notes\n", encoding="utf-8")
        return folder

    def test_a_kind_with_no_tools_gets_an_empty_folder_of_the_resolved_project(self, tmp_path: Path) -> None:
        checkout = self._checkout(tmp_path)

        space = ScratchChoice().for_no_tools(checkout / "qa" / "..")

        assert isinstance(space, EmptyFolder)
        assert space.project == checkout.resolve()
        assert space.area is None

    @pytest.mark.parametrize(
        ("subfolder", "folder"),
        [
            pytest.param(".", None, id="the-checkout"),
            pytest.param("qa", Path("x"), id="a-subfolder-with-a-named-folder"),
        ],
    )
    def test_a_read_only_kind_in_a_git_checkout_gets_a_throwaway_worktree(
        self, tmp_path: Path, subfolder: str, folder: Optional[Path]
    ) -> None:
        project = self._checkout(tmp_path) / subfolder

        space = run(ScratchChoice().for_read_only(project, folder))

        assert isinstance(space, ThrowawayWorktree)
        assert space.project == project.resolve()
        assert space.folder == folder
        assert space.area is None

    def test_a_read_only_kind_outside_git_gets_an_unisolated_folder(self, tmp_path: Path) -> None:
        plain_folder = self._plain_folder(tmp_path)

        space = run(ScratchChoice().for_read_only(plain_folder))

        assert isinstance(space, UnisolatedFolder)
        assert space.project == plain_folder.resolve()
        assert space.area is None

    def test_choosing_an_area_prepares_none(self, tmp_path: Path) -> None:
        checkout = self._checkout(tmp_path)
        plain_folder = self._plain_folder(tmp_path)
        choice = ScratchChoice()

        choice.for_no_tools(checkout)
        choice.for_no_tools(plain_folder)
        run(choice.for_read_only(checkout))
        run(choice.for_read_only(plain_folder))

        assert list(tmp_path.rglob(".*-hscaffold")) == []
