from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

TEST_FILE = "tests/test_app.py"


class TestTicketIntegrationTestsFirst:
    def _tasks(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=[TEST_FILE]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/app.py", "tests/**"]),
        ]

    def _wave(self, tmp_path: Path) -> Tuple[Path, TicketIntegration, JournalRecorder]:
        root = SampleRepository().create(tmp_path)
        tasks = self._tasks()
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin([TEST_FILE, "src/app.py"], [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress_folder = tmp_path / "progress"
        progress_folder.mkdir()
        progress = TicketProgressFile(progress_folder)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, None)
        return root, TicketIntegration(root, TICKET, tasks, recorder, progress, adapter), recorder

    def _hand_off(
        self,
        root: Path,
        recorder: JournalRecorder,
        task_id: str,
        writes: Dict[str, str],
        deletes: Optional[List[str]] = None,
        moves: Optional[Dict[str, str]] = None,
    ) -> None:
        folder = WorktreeFolder(root, TICKET)
        worktree = asyncio.run(folder.create(task_id))
        for name, text in writes.items():
            (worktree.path / name).write_text(text, encoding="utf-8")
        for name in deletes or []:
            (worktree.path / name).unlink()
        for source, target in (moves or {}).items():
            (worktree.path / source).rename(worktree.path / target)
        handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))
        asyncio.run(folder.remove(worktree))
        recorder.task_started(task_id)
        recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff.patch)

    def _pending(self, root: Path, task_id: str) -> bool:
        return asyncio.run(HandoffFile(root, TICKET).patch_path(task_id)).exists()

    def _state(self, recorder: JournalRecorder, task_id: str) -> JournalTaskState:
        journal = recorder.journal()
        assert journal is not None
        return next(task.state for task in journal.tasks if task.id == task_id)

    def test_an_implementer_that_deletes_a_test_of_a_test_writer_is_refused_and_nothing_is_applied(
        self, tmp_path: Path
    ) -> None:
        root, integration, recorder = self._wave(tmp_path)
        original = (root / TEST_FILE).read_text(encoding="utf-8")
        self._hand_off(root, recorder, "K02", {"src/app.py": "VALUE = 1\n"}, deletes=[TEST_FILE])

        refused = asyncio.run(integration.integrate(["K02"]))

        assert [refusal.task for refusal in refused] == ["K02"]
        assert TEST_FILE in refused[0].files
        assert (root / TEST_FILE).read_text(encoding="utf-8") == original
        assert (root / "src/app.py").read_text(encoding="utf-8") == "print('app')\n"
        assert not self._pending(root, "K02")
        assert self._state(recorder, "K02") == JournalTaskState.HANDED_OFF

    def test_an_implementer_that_moves_a_test_of_a_test_writer_is_refused_and_nothing_is_applied(
        self, tmp_path: Path
    ) -> None:
        root, integration, recorder = self._wave(tmp_path)
        self._hand_off(root, recorder, "K02", {}, moves={TEST_FILE: "tests/test_moved.py"})

        refused = asyncio.run(integration.integrate(["K02"]))

        assert [refusal.task for refusal in refused] == ["K02"]
        assert TEST_FILE in refused[0].files
        assert (root / TEST_FILE).exists()
        assert not (root / "tests/test_moved.py").exists()
        assert not self._pending(root, "K02")
        assert self._state(recorder, "K02") == JournalTaskState.HANDED_OFF

    def test_a_refused_implementer_does_not_stop_the_hand_off_of_another_task(self, tmp_path: Path) -> None:
        root, integration, recorder = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {TEST_FILE: "def test_app() -> None:\n    assert 1\n"})
        self._hand_off(root, recorder, "K02", {}, deletes=[TEST_FILE])

        refused = asyncio.run(integration.integrate(["K01", "K02"]))

        assert [refusal.task for refusal in refused] == ["K02"]
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert (root / TEST_FILE).read_text(encoding="utf-8") == "def test_app() -> None:\n    assert 1\n"

    def test_an_implementer_that_deletes_no_test_is_integrated_as_before(self, tmp_path: Path) -> None:
        root, integration, recorder = self._wave(tmp_path)
        self._hand_off(root, recorder, "K02", {"src/app.py": "VALUE = 1\n"})

        refused = asyncio.run(integration.integrate(["K02"]))

        assert refused == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "VALUE = 1\n"
        assert (root / TEST_FILE).exists()
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert not self._pending(root, "K02")
