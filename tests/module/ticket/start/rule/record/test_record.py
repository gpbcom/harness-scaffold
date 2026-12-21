from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord
from tests.module.ticket.run.helpers import git

TICKET = "T1.01"


class TestTicketRunRecord:
    def _checkout(self, root: Path) -> Path:
        git(root, "init", "-q", "-b", "develop")
        return root

    def _recorder(self, root: Path) -> JournalRecorder:
        pending = asyncio.run(HandoffFile(root, TICKET).folder())
        return JournalRecorder(pending.parent.parent.parent, TICKET)

    def _plan(self) -> List[Dict[str, JsonValue]]:
        return [
            {"id": "K01", "title": "One", "brief": "Build K01."},
            {"id": "K02", "title": "Two", "brief": "Build K02."},
        ]

    def _integrate(self, recorder: JournalRecorder, task_id: str) -> None:
        recorder.task_started(task_id)
        recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff=f"{task_id}.patch")
        recorder.task_integrated(task_id)

    def test_a_ticket_with_no_journal_has_not_started(self, tmp_path: Path) -> None:
        root = self._checkout(tmp_path)
        record = TicketRunRecord(root)
        assert asyncio.run(record.started(TICKET)) is False
        assert asyncio.run(record.complete(TICKET)) is False

    def test_a_begun_journal_is_started_and_not_complete(self, tmp_path: Path) -> None:
        root = self._checkout(tmp_path)
        self._recorder(root).begin(["docs/tickets/T1.01/"], self._plan())
        record = TicketRunRecord(root)
        assert asyncio.run(record.started(TICKET)) is True
        assert asyncio.run(record.complete(TICKET)) is False

    def test_a_journal_with_some_tasks_integrated_is_not_complete(self, tmp_path: Path) -> None:
        root = self._checkout(tmp_path)
        recorder = self._recorder(root)
        recorder.begin(["docs/tickets/T1.01/"], self._plan())
        self._integrate(recorder, "K01")
        assert asyncio.run(TicketRunRecord(root).complete(TICKET)) is False

    def test_a_journal_with_every_task_integrated_is_complete(self, tmp_path: Path) -> None:
        root = self._checkout(tmp_path)
        recorder = self._recorder(root)
        recorder.begin(["docs/tickets/T1.01/"], self._plan())
        self._integrate(recorder, "K01")
        self._integrate(recorder, "K02")
        assert asyncio.run(TicketRunRecord(root).complete(TICKET)) is True

    def test_an_unreadable_journal_is_not_complete(self, tmp_path: Path) -> None:
        root = self._checkout(tmp_path)
        recorder = self._recorder(root)
        recorder.begin(["docs/tickets/T1.01/"], self._plan())
        recorder.location().write_text("{ not json", encoding="utf-8")
        assert asyncio.run(TicketRunRecord(root).complete(TICKET)) is False

    def test_a_folder_that_is_no_checkout_has_not_started(self, tmp_path: Path) -> None:
        record = TicketRunRecord(tmp_path)
        assert asyncio.run(record.started(TICKET)) is False
        assert asyncio.run(record.complete(TICKET)) is False
