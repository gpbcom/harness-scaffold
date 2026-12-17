from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.factory.factory import TaskWorkerFactory
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTaskWorkerFactory:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    def _factory(self, root: Path, instruction: str = "") -> TaskWorkerFactory:
        task = a_task("K01", files=["src/new.py"])
        adapter = StandInWorkerAdapter(WorktreeFolder(root, TICKET).path, root, [task])
        return TaskWorkerFactory(root, TICKET, task, adapter, TicketTestLoad(a_config()), instruction)

    def test_it_creates_a_worker_that_has_not_run(self, root: Path) -> None:
        worker = self._factory(root).create()
        assert isinstance(worker, TaskWorker)
        assert worker.worktree is None
        assert worker.handoff is None
        assert worker.problem == ""

    def test_every_call_creates_a_new_worker(self, root: Path) -> None:
        factory = self._factory(root)
        assert factory.create() is not factory.create()

    def test_the_worker_it_creates_hands_off_the_task_changes(self, root: Path) -> None:
        worker = self._factory(root, "INSTRUCTION-MARKER").create()
        asyncio.run(worker.execute())
        assert worker.handoff is not None
        assert worker.handoff.files == ["src/new.py"]
