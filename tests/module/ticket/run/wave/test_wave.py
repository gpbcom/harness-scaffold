from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from hscaffold.module.ticket.run.worker.factory.factory import TaskWorkerFactory
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_limit, a_task, git, worktrees
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketWave:
    def _build(
        self,
        root: Path,
        tmp_path: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        max_agents: int = 8,
    ) -> Tuple[TicketWave, StandInWorkerAdapter, JournalRecorder, TicketProgressFile, TicketTestLoad]:
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        load = TicketTestLoad(a_config())
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        wave = TicketWave(root, TICKET, tasks, adapter, recorder, integration, progress, load, a_limit(max_agents))
        return wave, adapter, recorder, progress, load

    def _states(self, recorder: JournalRecorder) -> Dict[str, JournalTaskState]:
        journal = recorder.journal()
        assert journal is not None
        return {task.id: task.state for task in journal.tasks}

    def _sequence(self, adapter: StandInWorkerAdapter) -> List[Tuple[str, str]]:
        return [(str(line["event"]), str(line["task"])) for line in adapter.runs()]

    def test_the_tasks_of_a_wave_overlap_in_time(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"sleep-s": 1.5}],
            "K02": [{"sleep-s": 1.5}],
        }
        wave, adapter, _, _, _ = self._build(sample_repository, tmp_path, tasks, steps)

        asyncio.run(wave.complete(tasks))

        events = [event for event, _ in self._sequence(adapter)]
        assert events[:2] == ["start", "start"]

    def test_with_a_limit_of_one_no_two_tasks_overlap(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"sleep-s": 0.5}],
            "K02": [{"sleep-s": 0.5}],
        }
        wave, adapter, _, _, _ = self._build(sample_repository, tmp_path, tasks, steps, max_agents=1)

        asyncio.run(wave.complete(tasks))

        events = [event for event, _ in self._sequence(adapter)]
        assert events == ["start", "end", "start", "end"]

    def test_every_task_is_integrated_and_its_files_are_in_the_checkout_uncommitted(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        wave, _, recorder, _, _ = self._build(sample_repository, tmp_path, tasks)
        head = git(sample_repository, "rev-parse", "HEAD")

        asyncio.run(wave.complete(tasks))

        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}
        assert (sample_repository / "src" / "k01.py").is_file()
        assert (sample_repository / "src" / "k02.py").is_file()
        assert git(sample_repository, "rev-parse", "HEAD") == head

    def test_a_hand_off_left_by_a_killed_run_is_integrated_with_no_agent_run(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        wave, adapter, recorder, _, load = self._build(sample_repository, tmp_path, tasks)
        self._leave_handed_off(sample_repository, tasks[0], adapter, recorder, load)
        runs_before = len(adapter.runs())

        asyncio.run(wave.complete(tasks))

        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED
        assert len(adapter.runs()) == runs_before
        assert (sample_repository / "src" / "k01.py").is_file()

    def test_a_handed_off_task_whose_pending_files_are_gone_is_run_again(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        wave, adapter, recorder, _, load = self._build(sample_repository, tmp_path, tasks)
        self._leave_handed_off(sample_repository, tasks[0], adapter, recorder, load)
        for patch in (sample_repository / ".git").rglob("*.patch"):
            patch.unlink()
        runs_before = len(adapter.runs())

        asyncio.run(wave.complete(tasks))

        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED
        assert len(adapter.runs()) > runs_before
        assert (sample_repository / "src" / "k01.py").is_file()

    def test_the_assumptions_of_a_hand_off_reach_the_progress_file(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [
                {
                    "write": {"src/k01.py": "# K01\n"},
                    "answer": {"status": "done", "assumptions": ["The sample port is 8000."]},
                }
            ]
        }
        wave, _, _, progress, _ = self._build(sample_repository, tmp_path, tasks, steps)

        asyncio.run(wave.complete(tasks))

        assert any("The sample port is 8000." in text for text in progress.assumptions())
        text = (sample_repository / "docs" / "tickets" / TICKET / "PROGRESS.md").read_text(encoding="utf-8")
        assert "The sample port is 8000." in text

    def test_a_skipped_loading_is_logged_as_an_event(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01")]
        wave, _, _, progress, load = self._build(sample_repository, tmp_path, tasks)
        load.skipped["K01"] = "no test runner is installed"

        asyncio.run(wave.complete(tasks))

        assert any("no test runner is installed" in event for event in progress.events())

    def test_no_worktree_is_left(self, tmp_path: Path) -> None:
        sample_repository = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        wave, _, _, _, _ = self._build(sample_repository, tmp_path, tasks)
        before = worktrees(sample_repository)

        asyncio.run(wave.complete(tasks))

        assert worktrees(sample_repository) == before

    def _leave_handed_off(
        self,
        root: Path,
        task: PlanTask,
        adapter: StandInWorkerAdapter,
        recorder: JournalRecorder,
        load: TicketTestLoad,
    ) -> None:
        recorder.task_started(task.id)
        worker = TaskWorkerFactory(root, TICKET, task, adapter, load).create()
        asyncio.run(worker.execute())
        assert worker.handoff is not None
        recorder.task_ended(task.id, JournalTaskState.HANDED_OFF, worker.handoff.patch)
