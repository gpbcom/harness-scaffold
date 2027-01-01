from __future__ import annotations

import asyncio
import inspect
import io
import logging
from pathlib import Path
from typing import Awaitable, Callable, List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.module.ticket.progress.exception import SETicketProgressNoJournal
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.progress.status.status import TicketStatus
from tests.module.ticket.progress.status.helpers import (
    STOPPED_AT,
    a_console,
    a_live_run,
    a_meter,
    a_project,
    a_recorder,
    a_ticket,
    end_run,
    ticket_folder,
)


class TestTicketStatus:
    def _status(
        self, root: Path, sleep: Optional[Callable[[float], Awaitable[None]]] = None
    ) -> Tuple[TicketStatus, io.StringIO]:
        console, output = a_console()
        flow = TicketStatus(root, console=console, meter=a_meter(), sleep=sleep, clock=lambda: STOPPED_AT)
        return flow, output

    def _headers(self, output: io.StringIO, ticket_id: str) -> List[str]:
        return [line for line in output.getvalue().splitlines() if line.startswith(f"{ticket_id} ")]

    def _running(self, root: Path, ticket_id: str, title: str = "Sample title") -> None:
        a_live_run(root, ticket_id, a_ticket(root, ticket_id, title))

    def test_record_stop_and_sources_are_coroutines(self) -> None:
        assert inspect.iscoroutinefunction(TicketStatus.record_stop)
        assert inspect.iscoroutinefunction(TicketStatus.sources)

    def test_one_report_is_printed_for_a_run_with_its_agents_cpu_and_ram(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        a_live_run(root, "T1.01", a_ticket(root, "T1.01", "Sample title", ["K01", "K02"]))
        flow, output = self._status(root)
        assert asyncio.run(flow.status()) == ExitCode.SUCCESS
        printed = output.getvalue()
        headers = self._headers(output, "T1.01")
        assert len(headers) == 1
        assert headers[0].startswith("T1.01 Sample title")
        assert "report 1" in headers[0]
        lines = printed.splitlines()
        for task_id in ("K01", "K02"):
            assert len([line for line in lines if line.startswith(f"{task_id} ") and f"Task {task_id}" in line]) == 1
        assert "CPU 37%" in printed
        assert "RAM " in printed

    def test_with_no_journal_it_says_that_no_run_has_one(self, tmp_path: Path) -> None:
        flow, output = self._status(a_project(tmp_path))
        assert asyncio.run(flow.status()) == ExitCode.SUCCESS
        assert TicketStatus.NO_RUN_TEXT in output.getvalue()

    @pytest.mark.parametrize(("stopped", "run"), [(True, None), (False, "T1.01")])
    def test_stopped_and_run_are_refused_without_each_other(
        self, tmp_path: Path, stopped: bool, run: Optional[str]
    ) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        flow, output = self._status(root)
        assert asyncio.run(flow.status(stopped=stopped, run=run, reason="Lunch")) == ExitCode.USAGE
        assert TicketStatus.USAGE_TEXT in output.getvalue()
        assert JournalEventKind.STOP not in [event.kind for event in a_recorder(root, "T1.01").events()]

    def test_a_hand_stop_is_journalled_written_to_progress_and_reported(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        flow, output = self._status(root)
        with caplog.at_level(logging.DEBUG):
            code = asyncio.run(flow.status(stopped=True, run="T1.01", reason="Out of quota"))
        assert code == ExitCode.SUCCESS
        event = a_recorder(root, "T1.01").events()[-1]
        assert (event.kind, event.by, event.reason, event.time) == (
            JournalEventKind.STOP,
            "person",
            "Out of quota",
            STOPPED_AT,
        )
        events = TicketProgressFile(ticket_folder(root, "T1.01")).events()
        assert events == [TicketStatus.STOPPED_EVENT.format(reason="Out of quota")]
        headers = self._headers(output, "T1.01")
        assert len(headers) == 1
        assert headers[0].endswith("stopped")
        assert "Out of quota" not in caplog.text

    def test_a_hand_stop_with_no_reason_says_so_in_progress(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        flow, _ = self._status(root)
        asyncio.run(flow.record_stop("T1.01", None))
        events = TicketProgressFile(ticket_folder(root, "T1.01")).events()
        assert events == [TicketStatus.STOPPED_EVENT.format(reason=TicketStatus.NO_REASON)]
        assert a_recorder(root, "T1.01").events()[-1].reason is None

    def test_recording_a_stop_of_a_ticket_with_no_journal_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        a_ticket(root, "T1.01", "Sample title")
        flow, _ = self._status(root)
        with pytest.raises(SETicketProgressNoJournal):
            asyncio.run(flow.record_stop("T1.01", "Lunch"))

    def test_stopping_a_ticket_with_no_journal_fails_with_a_message(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        a_ticket(root, "T1.01", "Sample title")
        flow, output = self._status(root)
        assert asyncio.run(flow.status(stopped=True, run="T1.01", reason="Lunch")) == ExitCode.FAILURE
        assert output.getvalue().strip()
        assert not a_recorder(root, "T1.01").exists()

    def test_only_the_given_refs_are_reported(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        self._running(root, "T1.02")
        flow, output = self._status(root)
        assert asyncio.run(flow.status(refs=["T1.02"])) == ExitCode.SUCCESS
        assert self._headers(output, "T1.01") == []
        assert len(self._headers(output, "T1.02")) == 1

    def test_without_refs_every_journal_has_one_source_in_order_with_its_title(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        a_live_run(root, "T1.02", a_ticket(root, "T1.02", None))
        self._running(root, "T1.01", "First title")
        flow, _ = self._status(root)
        sources = asyncio.run(flow.sources(None))
        assert [(source.recorder.ticket, source.title) for source in sources] == [
            ("T1.01", "First title"),
            ("T1.02", "T1.02"),
        ]

    def test_a_journal_removed_while_listed_is_left_out_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        self._running(root, "T1.02")
        a_recorder(root, "T1.02").location().unlink()
        flow, output = self._status(root)
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(flow.status()) == ExitCode.SUCCESS
        assert len(self._headers(output, "T1.01")) == 1
        assert self._headers(output, "T1.02") == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    @pytest.mark.parametrize(
        ("state", "expected"),
        [(JournalTaskState.HANDED_OFF, ExitCode.SUCCESS), (JournalTaskState.FAILED, ExitCode.FAILURE)],
    )
    def test_watching_follows_a_run_until_it_ends(
        self, tmp_path: Path, state: JournalTaskState, expected: ExitCode
    ) -> None:
        root = a_project(tmp_path)
        self._running(root, "T1.01")
        delays: List[float] = []

        async def sleep(delay: float) -> None:
            delays.append(delay)
            assert len(delays) == 1
            end_run(a_recorder(root, "T1.01"), state)

        flow, output = self._status(root, sleep)
        assert asyncio.run(flow.status(watch=True)) == expected
        assert delays == [OrchestratorConfig().report_interval_s]
        assert len(self._headers(output, "T1.01")) == 2
