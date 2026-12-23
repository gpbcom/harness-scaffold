from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, worktrees
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

Steps = Dict[str, List[Dict[str, JsonValue]]]


class TestTaskWorkerKeep:
    def _execute(self, root: Path, steps: Optional[Steps] = None) -> TaskWorker:
        task = a_task("K01")
        adapter = StandInWorkerAdapter(WorktreeFolder(root, TICKET).path, root, [task], steps)
        worker = TaskWorker(root, TICKET, task, adapter, TicketTestLoad(a_config()), "")
        asyncio.run(worker.execute())
        return worker

    def _kept(self, root: Path) -> List[Path]:
        return [path.resolve() for path in WorktreeFolder(root, TICKET).keep.kept()]

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    @pytest.mark.parametrize(
        "steps",
        [{"K01": [{"answer": {"status": "failed", "problem": "No."}}]}, {"K01": [{"commit": True}]}],
        ids=["failed", "committed"],
    )
    def test_the_worktree_of_a_worker_with_no_hand_off_is_kept_and_listed(self, root: Path, steps: Steps) -> None:
        worker = self._execute(root, steps)
        assert worker.handoff is None
        assert worker.worktree is not None
        assert worker.worktree.path.resolve() in self._kept(root)
        assert worker.worktree.path.exists()
        assert any(str(worker.worktree.path.name) in line for line in worktrees(root))

    def test_the_worktree_of_a_worker_that_handed_off_is_removed(self, root: Path) -> None:
        before = worktrees(root)
        worker = self._execute(root)
        assert worker.handoff is not None
        assert self._kept(root) == []
        assert worktrees(root) == before

    def test_a_worker_that_never_started_keeps_nothing(self, root: Path) -> None:
        task = a_task("K01")
        adapter = StandInWorkerAdapter(WorktreeFolder(root, TICKET).path, root, [task])
        worker = TaskWorker(root, TICKET, task, adapter, TicketTestLoad(a_config()), "")
        asyncio.run(worker.close())
        assert self._kept(root) == []
