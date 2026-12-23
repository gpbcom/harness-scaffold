from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_limit, a_task
from tests.module.ticket.run.worker.stand_in_ending import StandInEndingAdapter

FAILED: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "the build broke"}}


class TestTicketWaveFinal:
    def _build(
        self,
        root: Path,
        tmp_path: Path,
        tasks: List[PlanTask],
        endings: Dict[str, int],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
    ) -> Tuple[TicketWave, StandInEndingAdapter, JournalRecorder]:
        adapter = StandInEndingAdapter(tmp_path / "stand-in", root, tasks, endings, steps=steps)
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        load = TicketTestLoad(a_config())
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        wave = TicketWave(root, TICKET, tasks, adapter, recorder, integration, progress, load, a_limit())
        return wave, adapter, recorder

    def _states(self, recorder: JournalRecorder) -> Dict[str, JournalTaskState]:
        journal = recorder.journal()
        assert journal is not None
        return {task.id: task.state for task in journal.tasks}

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    def test_a_final_task_is_not_run_again_and_stops_the_run_with_its_problem(self, root: Path, tmp_path: Path) -> None:
        tasks = [a_task("K01")]
        wave, adapter, _ = self._build(root, tmp_path, tasks, {"K01": 2})

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(wave.complete(tasks))

        assert "K01" in raised.value.cause
        assert "turn-limit" in raised.value.cause
        assert adapter.ran("K01") == 2
        assert len(adapter.prompts("K01")) == 2 < 2 * TicketWave.ATTEMPTS_MAX

    def test_the_other_tasks_of_the_wave_stay_integrated_when_a_task_is_final(self, root: Path, tmp_path: Path) -> None:
        tasks = [a_task("K01"), a_task("K02")]
        wave, _, recorder = self._build(root, tmp_path, tasks, {"K01": 2})

        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(wave.complete(tasks))

        assert self._states(recorder)["K02"] == JournalTaskState.INTEGRATED
        assert self._states(recorder)["K01"] != JournalTaskState.INTEGRATED

    def test_a_task_that_ends_once_is_retried_inside_its_worker_and_integrated(
        self, root: Path, tmp_path: Path
    ) -> None:
        tasks = [a_task("K01")]
        wave, adapter, recorder = self._build(root, tmp_path, tasks, {"K01": 1})

        asyncio.run(wave.complete(tasks))

        assert adapter.ran("K01") == 2
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED

    def test_the_other_tasks_keep_their_attempts(self, root: Path, tmp_path: Path) -> None:
        tasks = [a_task("K01"), a_task("K02")]
        wave, adapter, recorder = self._build(root, tmp_path, tasks, {"K01": 1}, {"K02": [FAILED]})

        asyncio.run(wave.complete(tasks))

        assert len(adapter.prompts("K02")) == 2
        assert "the build broke" in adapter.prompts("K02")[1]
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}

    def test_a_task_that_fails_twice_without_ending_stops_after_its_attempts(self, root: Path, tmp_path: Path) -> None:
        tasks = [a_task("K02")]
        wave, adapter, _ = self._build(root, tmp_path, tasks, {}, {"K02": [FAILED, FAILED, FAILED]})

        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(wave.complete(tasks))

        assert len(adapter.prompts("K02")) == TicketWave.ATTEMPTS_MAX
