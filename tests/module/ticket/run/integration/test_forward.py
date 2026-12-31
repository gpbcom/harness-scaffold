from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunConflictUnresolved, SETicketRunDocumentClaimed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketIntegrationForward:
    def _wave(
        self, tmp_path: Path, steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None
    ) -> Tuple[Path, TicketIntegration, JournalRecorder, TicketProgressFile]:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01", files=["src/app.py"]), a_task("K02", files=["README.md"])]
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin(["src/app.py", "README.md"], [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress_folder = tmp_path / "progress"
        progress_folder.mkdir()
        progress = TicketProgressFile(progress_folder)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        if steps is None:
            integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        else:
            credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
            integration = TicketIntegration(
                root,
                TICKET,
                tasks,
                recorder,
                progress,
                adapter,
                config=a_config(),
                journal=CallJournal(root),
                throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle"),
                credit=credit,
            )
        return root, integration, recorder, progress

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

    def _own_files(self, recorder: JournalRecorder) -> List[str]:
        journal = recorder.journal()
        assert journal is not None
        return list(journal.own_files)

    def _state(self, recorder: JournalRecorder, task_id: str) -> JournalTaskState:
        journal = recorder.journal()
        assert journal is not None
        return next(task.state for task in journal.tasks if task.id == task_id)

    def test_a_given_file_joins_the_task_and_the_own_files_once(self, tmp_path: Path) -> None:
        _, integration, recorder, progress = self._wave(tmp_path)

        integration.give("K01", "docs/notes.md")
        integration.give("K01", "docs/notes.md")

        assert "docs/notes.md" in integration.ownership["K01"]
        assert "docs/notes.md" not in integration.ownership["K02"]
        assert self._own_files(recorder).count("docs/notes.md") == 1
        assert TicketIntegration.GIVEN_EVENT.format(task="K01", path="docs/notes.md") in progress.events()

    @pytest.mark.parametrize(
        ("task_id", "path", "error_class"),
        [
            ("K01", f"docs/tickets/{TICKET}/PLAN.md", SETicketRunDocumentClaimed),
            ("K99", "docs/notes.md", SETicketRunConflictUnresolved),
        ],
        ids=["a-ticket-document", "an-unknown-task"],
    )
    def test_a_file_that_cannot_be_given_is_refused_and_nothing_changes(
        self, tmp_path: Path, task_id: str, path: str, error_class: type
    ) -> None:
        _, integration, recorder, progress = self._wave(tmp_path)
        own_files = self._own_files(recorder)

        with pytest.raises(error_class):
            integration.give(task_id, path)

        assert path not in integration.ownership.get(task_id, [])
        assert self._own_files(recorder) == own_files
        assert progress.events() == []

    def test_nothing_is_forwarded_at_first(self, tmp_path: Path) -> None:
        _, integration, _, _ = self._wave(tmp_path)

        assert integration.forwarded == []

    def test_a_change_to_another_tasks_file_is_forwarded_and_not_applied(self, tmp_path: Path) -> None:
        root, integration, recorder, progress = self._wave(tmp_path)
        readme = (root / "README.md").read_text(encoding="utf-8")
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n", "README.md": "# Taken\n"})

        refused = asyncio.run(integration.integrate(["K01"]))

        assert refused == []
        assert (root / "README.md").read_text(encoding="utf-8") == readme
        assert (root / "src/app.py").read_text(encoding="utf-8") == "VALUE = 1\n"
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert [(change.task, change.owner, change.file) for change in integration.forwarded] == [
            ("K01", "K02", "README.md")
        ]
        assert "+# Taken" in integration.forwarded[0].diff
        event = TicketIntegration.FORWARD_EVENT.format(task="K01", path="README.md", owner="K02")
        assert progress.events().count(event) == 1

    def test_taking_the_forwarded_changes_returns_them_and_empties_the_list(self, tmp_path: Path) -> None:
        root, integration, recorder, _ = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {"README.md": "# Taken\n"})
        asyncio.run(integration.integrate(["K01"]))

        taken = integration.take_forwarded()

        assert [change.file for change in taken] == ["README.md"]
        assert integration.forwarded == []
        assert integration.take_forwarded() == []

    def test_a_forwarded_file_is_not_applied_with_the_rest_of_a_conflicting_patch(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, _ = self._wave(tmp_path, steps)
        readme = (root / "README.md").read_text(encoding="utf-8")
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n", "README.md": "# Taken\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        head = git(root, "rev-parse", "HEAD")

        refused = asyncio.run(integration.integrate(["K01"]))

        assert refused == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "merged\n"
        assert (root / "README.md").read_text(encoding="utf-8") == readme
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert git(root, "rev-parse", "HEAD") == head
