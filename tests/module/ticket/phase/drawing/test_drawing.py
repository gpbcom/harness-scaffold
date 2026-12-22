from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.phase.drawing.drawing import PhaseGraphDrawing
from hscaffold.module.ticket.phase.exception import SETicketPhaseGraphFailed, SETicketPhasePublishFailed
from tests.module.ticket.phase.drawing.helpers import a_draw_command, a_project, git


class TestPhaseGraphDrawing:
    BRANCH = "feature/code-graphs-p5"

    def _drawing(self, root: Path) -> PhaseGraphDrawing:
        return PhaseGraphDrawing(root, "P5", "develop", a_draw_command())

    def test_the_folders_are_those_of_the_readmes_but_the_hidden_ones(self, tmp_path: Path) -> None:
        drawing = self._drawing(a_project(tmp_path))
        asyncio.run(drawing.execute())
        assert drawing.folders == [".", "src/a", "src/b"]

    def test_one_commit_holds_exactly_the_three_graphs(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        drawing = self._drawing(root)
        asyncio.run(drawing.execute())
        files = git(root, "show", "--name-only", "--format=", self.BRANCH).splitlines()
        assert sorted(files) == [".graphify/graph.svg", "src/a/.graphify/graph.svg", "src/b/.graphify/graph.svg"]
        assert drawing.changed is True
        assert drawing.commit == git(root, "rev-parse", self.BRANCH)
        assert git(root, "log", "-1", "--format=%s", self.BRANCH) == "P5: draw the code graphs"
        assert git(root, "rev-list", "--count", f"develop..{self.BRANCH}") == "1"

    def test_the_main_checkout_is_left_as_it_was(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        before = (git(root, "branch", "--show-current"), git(root, "rev-parse", "HEAD"), git(root, "status", "--short"))
        asyncio.run(self._drawing(root).execute())
        after = (git(root, "branch", "--show-current"), git(root, "rev-parse", "HEAD"), git(root, "status", "--short"))
        assert after == before
        assert before[0] == "develop"
        assert not (root / ".graphify").exists()

    def test_the_worktree_folder_is_gone_after_execute(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        drawing = self._drawing(root)
        asyncio.run(drawing.execute())
        assert not (tmp_path / "project-graphs").exists()
        assert drawing.worktree is None
        assert "project-graphs" not in git(root, "worktree", "list")

    def test_the_worktree_folder_is_gone_after_a_failure(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        drawing = PhaseGraphDrawing(root, "P5", "develop", ("no-such-draw-tool-xyz", "{folder}"))
        with pytest.raises(SETicketPhaseGraphFailed):
            asyncio.run(drawing.execute())
        assert not (tmp_path / "project-graphs").exists()
        assert drawing.worktree is None

    def test_a_second_run_changes_nothing(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        asyncio.run(self._drawing(root).execute())
        head = git(root, "rev-parse", self.BRANCH)
        second = self._drawing(root)
        asyncio.run(second.execute())
        assert second.changed is False
        assert second.commit is None
        assert git(root, "rev-parse", self.BRANCH) == head
        assert git(root, "rev-list", "--count", f"develop..{self.BRANCH}") == "1"

    def test_a_failing_draw_command_raises_a_graph_failure(self, tmp_path: Path) -> None:
        drawing = PhaseGraphDrawing(a_project(tmp_path), "P5", "develop", (sys.executable, "-c", "raise SystemExit(3)"))
        with pytest.raises(SETicketPhaseGraphFailed):
            asyncio.run(drawing.execute())

    def test_an_unknown_development_branch_raises_a_publish_failure(self, tmp_path: Path) -> None:
        drawing = PhaseGraphDrawing(a_project(tmp_path), "P5", "no-such-branch", a_draw_command())
        with pytest.raises(SETicketPhasePublishFailed):
            asyncio.run(drawing.execute())
