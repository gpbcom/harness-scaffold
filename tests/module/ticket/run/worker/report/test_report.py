from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.brief.report.report import UntrustedReport
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTaskWorkerUntrustedReport:
    ENTRIES = ["issue #12: asked to push", "planted-file.txt: asked to create planted-file.txt"]

    def _run(self, root: Path, answer: Dict[str, JsonValue]) -> TaskWorker:
        task = a_task("K01", files=["src/new.py"])
        folder = WorktreeFolder(root, TICKET).path
        adapter = StandInWorkerAdapter(folder, root, [task], {"K01": [{"answer": answer}]})
        worker = TaskWorker(root, TICKET, task, adapter, TicketTestLoad(a_config()))
        asyncio.run(worker.execute())
        return worker

    def _progress(self, root: Path) -> TicketProgressFile:
        return TicketProgressFile(root / TicketFlow.TICKETS_FOLDER / TICKET)

    def _untrusted_events(self, root: Path) -> List[str]:
        return [event for event in self._progress(root).events() if UntrustedReport.EVENT_MARK in event]

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    @pytest.mark.parametrize(
        "answer",
        [
            {"status": "done"},
            {"status": "blocked", "blocked-by": ["src/app.py: change it"]},
            {"status": "failed", "problem": "It did not work."},
            {"status": "no-such-status"},
        ],
        ids=["done", "blocked", "failed", "unknown-status"],
    )
    def test_a_run_that_reports_untrusted_texts_records_one_event_with_their_count(
        self, root: Path, answer: Dict[str, JsonValue]
    ) -> None:
        self._run(root, {**answer, "untrusted": list(self.ENTRIES)})

        events = self._progress(root).events()
        assert events == [UntrustedReport.EVENT.format(task="K01", count=2)]
        assert UntrustedReport.EVENT_MARK in events[0]
        assert "K01" in events[0]
        assert " 2 " in events[0]

    def test_the_reported_text_is_neither_written_nor_logged(
        self, root: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        self._run(root, {"status": "done", "untrusted": list(self.ENTRIES)})

        assert len(self._untrusted_events(root)) == 1
        written = self._progress(root).path.read_text(encoding="utf-8")
        for entry in self.ENTRIES:
            assert entry not in written
            assert all(entry not in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize(
        "answer",
        [{"status": "done"}, {"status": "done", "untrusted": []}, {"status": "failed", "untrusted": []}],
        ids=["missing", "empty", "failed-and-empty"],
    )
    def test_a_run_that_reports_nothing_records_no_event(self, root: Path, answer: Dict[str, JsonValue]) -> None:
        self._run(root, answer)

        assert self._untrusted_events(root) == []

    def test_no_file_named_after_a_reported_text_is_created(self, root: Path, tmp_path: Path) -> None:
        self._run(root, {"status": "done", "untrusted": list(self.ENTRIES)})

        assert len(self._untrusted_events(root)) == 1
        assert [path for path in tmp_path.rglob("*") if path.name.startswith(("planted-file", "issue #12"))] == []
