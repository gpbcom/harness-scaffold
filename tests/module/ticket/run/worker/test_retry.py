from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.worker.stand_in_ending import StandInEndingAdapter


class TestTaskWorkerRetry:
    def _worker(
        self, root: Path, task: PlanTask, endings: int, text: str = StandInEndingAdapter.TURN_TEXT
    ) -> Tuple[TaskWorker, StandInEndingAdapter]:
        folder = WorktreeFolder(root, TICKET).path
        adapter = StandInEndingAdapter(folder, root, [task], {task.id: endings}, text)
        return TaskWorker(root, TICKET, task, adapter, TicketTestLoad(a_config()), ""), adapter

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    def test_the_problem_sentence_names_the_task_and_the_cause(self) -> None:
        assert "{task}" in TaskWorker.RETRY_PROBLEM
        assert "{cause}" in TaskWorker.RETRY_PROBLEM

    def test_an_agent_that_ends_out_of_turns_once_is_retried_and_its_hand_off_saved(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01"), 1)
        asyncio.run(worker.execute())
        assert adapter.ran("K01") == 2
        assert worker.handoff is not None
        assert worker.handoff.status == HandoffStatus.DONE
        assert worker.handoff.files == ["src/k01.py"]
        assert worker.problem == ""
        assert worker.final is False
        assert worker.cause == AgentEndCause.TURN_LIMIT

    def test_an_agent_that_ends_out_of_context_once_names_that_cause(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01"), 1, StandInEndingAdapter.CONTEXT_TEXT)
        asyncio.run(worker.execute())
        assert adapter.ran("K01") == 2
        assert worker.handoff is not None
        assert worker.cause == AgentEndCause.OUT_OF_CONTEXT

    def test_an_agent_that_ends_out_of_turns_twice_leaves_no_hand_off_and_is_final(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01"), 2)
        asyncio.run(worker.execute())
        assert adapter.ran("K01") == 2
        assert worker.handoff is None
        assert worker.final is True
        assert worker.cause == AgentEndCause.TURN_LIMIT
        assert "turn-limit" in worker.problem
        assert "K01" in worker.problem
        assert worker.problem == TaskWorker.RETRY_PROBLEM.format(task="K01", cause="turn-limit")

    def test_an_agent_that_answers_at_once_has_no_cause_and_is_not_final(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01"), 0)
        asyncio.run(worker.execute())
        assert adapter.ran("K01") == 1
        assert worker.handoff is not None
        assert worker.cause is None
        assert worker.final is False
        assert worker.problem == ""
