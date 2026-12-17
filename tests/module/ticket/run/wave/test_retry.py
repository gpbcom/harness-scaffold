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
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

FAILED: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "the build broke"}}


class TestTicketWaveRetry:
    def _build(
        self,
        root: Path,
        tmp_path: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
    ) -> Tuple[TicketWave, StandInWorkerAdapter, JournalRecorder, TicketProgressFile]:
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        load = TicketTestLoad(a_config())
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        wave = TicketWave(root, TICKET, tasks, adapter, recorder, integration, progress, load, a_limit())
        return wave, adapter, recorder, progress

    def _states(self, recorder: JournalRecorder) -> Dict[str, JournalTaskState]:
        journal = recorder.journal()
        assert journal is not None
        return {task.id: task.state for task in journal.tasks}

    def _prompts(self, adapter: StandInWorkerAdapter, task_id: str) -> List[str]:
        return [request.prompt for request in adapter.requests if f"Task: {task_id}" in request.prompt]

    def test_a_task_that_fails_once_is_run_again_with_the_problem_and_integrated(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        wave, adapter, recorder, progress = self._build(sample_repository, tmp_path, tasks, {"K01": [FAILED]})

        asyncio.run(wave.complete(tasks))

        prompts = self._prompts(adapter, "K01")
        assert len(prompts) == 2
        assert "the build broke" in prompts[1]
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED
        assert any("K01 is run again" in event for event in progress.events())

    def test_a_task_that_fails_twice_stops_the_run_and_the_others_stay_integrated(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        wave, _, recorder, _ = self._build(sample_repository, tmp_path, tasks, {"K01": [FAILED, FAILED]})

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(wave.complete(tasks))

        assert "K01" in raised.value.cause
        assert "the build broke" in raised.value.cause
        assert self._states(recorder)["K02"] == JournalTaskState.INTEGRATED

    def test_a_patch_outside_its_task_goes_back_to_its_task_with_the_files_named(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {"K01": [{"write": {"other/other.py": "# other\n"}}]}
        wave, adapter, recorder, _ = self._build(sample_repository, tmp_path, tasks, steps)

        asyncio.run(wave.complete(tasks))

        prompts = self._prompts(adapter, "K01")
        assert len(prompts) == 2
        assert "other/other.py" in prompts[1]
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED
        assert not (sample_repository / "other" / "other.py").exists()

    def test_a_second_refusal_stops_the_run(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        outside: Dict[str, JsonValue] = {"write": {"other/other.py": "# other\n"}}
        wave, _, recorder, _ = self._build(sample_repository, tmp_path, tasks, {"K01": [outside, outside]})

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(wave.complete(tasks))

        assert "K01" in raised.value.cause
        assert self._states(recorder)["K01"] != JournalTaskState.INTEGRATED
        assert not (sample_repository / "other" / "other.py").exists()

    def test_a_blocked_task_sends_its_file_to_the_owner_then_runs_once_more(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{}, {"write": {"src/k01.py": "# fixed\n"}}],
            "K02": [
                {
                    "write": {"src/k02.py": "# first\n"},
                    "answer": {"status": "blocked", "blocked-by": ["src/k01.py: add a function"]},
                },
                {"write": {}},
            ],
        }
        wave, adapter, recorder, progress = self._build(sample_repository, tmp_path, tasks, steps)

        asyncio.run(wave.complete(tasks))

        assert len(self._prompts(adapter, "K01")) == 2
        assert len(self._prompts(adapter, "K02")) == 2
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}
        assert "fixed" in (sample_repository / "src" / "k01.py").read_text(encoding="utf-8")
        assert any("K01 fixed src/k01.py for K02" in event for event in progress.events())

    def test_what_a_blocked_task_had_written_is_kept(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K02": [
                {
                    "write": {"src/k02.py": "# first\n"},
                    "answer": {"status": "blocked", "blocked-by": ["src/k01.py: add a function"]},
                },
                {"write": {}},
            ],
        }
        wave, _, _, _ = self._build(sample_repository, tmp_path, tasks, steps)

        asyncio.run(wave.complete(tasks))

        assert (sample_repository / "src" / "k02.py").read_text(encoding="utf-8") == "# first\n"

    def test_a_file_no_integrated_task_owns_stops_the_run_with_the_file_named(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K02": [{"answer": {"status": "blocked", "blocked-by": ["src/nobody.py: add a function"]}}]
        }
        wave, _, recorder, _ = self._build(sample_repository, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(wave.complete(tasks))

        assert "src/nobody.py" in raised.value.cause
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED

    def test_a_task_blocked_twice_stops_the_run_with_the_file_named(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        blocked: Dict[str, JsonValue] = {"answer": {"status": "blocked", "blocked-by": ["src/k01.py: add a function"]}}
        wave, _, _, _ = self._build(sample_repository, tmp_path, tasks, {"K02": [blocked, blocked]})

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(wave.complete(tasks))

        assert "K02" in raised.value.cause
        assert "src/k01.py" in raised.value.cause

    def test_no_task_runs_more_than_the_attempts_maximum(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {"K01": [FAILED, FAILED, FAILED, FAILED]}
        wave, adapter, _, _ = self._build(sample_repository, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(wave.complete(tasks))

        assert len(self._prompts(adapter, "K01")) == TicketWave.ATTEMPTS_MAX
