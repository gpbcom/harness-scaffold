from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunDocumentClaimed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

FOLDER = f"docs/tickets/{TICKET}"


class TestTicketIntegrationDocument:
    def _wave(
        self, root: Path, tmp_path: Path, tasks: List[PlanTask], progress_folder: Path
    ) -> Tuple[TicketIntegration, JournalRecorder, TicketProgressFile]:
        files = [path for task in tasks for path in task.files]
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin(files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress_folder.mkdir(parents=True, exist_ok=True)
        progress = TicketProgressFile(progress_folder)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        return integration, recorder, progress

    def _hand_off(self, root: Path, recorder: JournalRecorder, task_id: str, changes: Dict[str, str]) -> None:
        folder = WorktreeFolder(root, TICKET)
        worktree = asyncio.run(folder.create(task_id))
        for name, text in changes.items():
            target = worktree.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))
        asyncio.run(folder.remove(worktree))
        recorder.task_started(task_id)
        recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff.patch)

    def test_a_new_file_of_the_folder_of_a_task_joins_it_and_the_approval_stays(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01", files=["src/app.py"])]
        plan = write_approved_plan(root, tasks)
        written = plan.path.read_bytes()
        integration, recorder, progress = self._wave(root, tmp_path, tasks, root / FOLDER)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n", "src/extra.py": "EXTRA = 1\n"})
        assert asyncio.run(integration.integrate(["K01"])) == []
        assert "src/extra.py" in integration.ownership["K01"]
        journal = recorder.journal()
        assert journal is not None
        assert "src/extra.py" in journal.own_files
        assert TicketIntegration.APPENDED_EVENT.format(task="K01", path="src/extra.py") in progress.events()
        assert plan.path.read_bytes() == written
        assert plan.approved()

    @pytest.mark.parametrize("name", ["PLAN.md", "REVIEW.md"])
    def test_a_document_of_the_ticket_is_never_adopted_by_a_task(self, tmp_path: Path, name: str) -> None:
        root = SampleRepository().create(tmp_path)
        owned = f"{FOLDER}/notes.md"
        beside = f"{FOLDER}/0-extra.md"
        document = f"{FOLDER}/{name}"
        tasks = [a_task("K01", files=[owned])]
        integration, recorder, progress = self._wave(root, tmp_path, tasks, tmp_path / "progress")
        self._hand_off(root, recorder, "K01", {beside: "Extra.\n", document: "Taken.\n"})
        with pytest.raises(SETicketRunDocumentClaimed) as error:
            asyncio.run(integration.integrate(["K01"]))
        assert document in error.value.cause
        assert integration.ownership["K01"] == [owned]
        journal = recorder.journal()
        assert journal is not None
        assert journal.own_files == [owned]
        assert progress.events() == []
