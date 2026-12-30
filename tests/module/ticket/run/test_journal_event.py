from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.module.ticket.exception import SETicketPlanNotApproved
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from hscaffold.module.ticket.run.run import TicketRun
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_limit, a_task, git, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketRunJournalEvents:
    def _plan(self) -> List[PlanTask]:
        return [a_task("K01"), a_task("K02", depends_on=["K01"])]

    def _runner(
        self,
        root: Path,
        stand_in: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
    ) -> TicketRun:
        adapter = StandInWorkerAdapter(stand_in, root, tasks, steps)
        return TicketRunFactory(root, TICKET, adapter=adapter, limit=a_limit()).create()

    def _journal(self, root: Path) -> JournalRecorder:
        common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        return JournalRecorder(common, TICKET)

    def test_a_run_records_its_launch_with_the_pid_of_its_process_and_then_its_end(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        asyncio.run(self._runner(root, tmp_path / "stand-in", tasks).execute())
        events = self._journal(root).events()
        assert [event.kind for event in events] == [JournalEventKind.LAUNCH, JournalEventKind.END]
        assert events[0].pid == os.getpid()
        assert [event.by for event in events] == ["engine", "engine"]

    def test_a_run_after_a_recorded_stop_adds_a_new_launch_after_the_stop(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        failure: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
        first = self._runner(root, tmp_path / "first", tasks, {"K02": [failure, dict(failure)]})
        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(first.execute())
        self._journal(root).record_event(JournalEventKind.STOP, by="a-person", reason="Stopped by hand.")
        asyncio.run(self._runner(root, tmp_path / "second", tasks).execute())
        events = self._journal(root).events()
        assert [event.kind for event in events] == [
            JournalEventKind.LAUNCH,
            JournalEventKind.END,
            JournalEventKind.STOP,
            JournalEventKind.LAUNCH,
            JournalEventKind.END,
        ]
        assert events[3].pid == os.getpid()

    def test_a_run_refused_before_its_journal_exists_records_nothing_and_closes_quietly(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks, approved=False)
        runner = self._runner(root, tmp_path / "stand-in", tasks)
        with pytest.raises(SETicketPlanNotApproved):
            asyncio.run(runner.execute())
        asyncio.run(runner.close())
        assert not self._journal(root).exists()
        assert self._journal(root).events() == []
