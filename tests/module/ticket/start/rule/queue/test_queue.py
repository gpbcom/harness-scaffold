from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.queue.queue import StartQueueLog

TICKET = "T1.01"
FIRST = "The prerequisite T1.02 is not done."
SECOND = "The file src/a.py is held by T1.03."
HELD_PREFIX = "Held by the start rule: "


class TestStartQueueLog:
    def _verdict(self, *reasons: str, state: StartState = StartState.HELD) -> StartVerdict:
        return StartVerdict(ticket=TICKET, state=state, reasons=list(reasons))

    def _progress(self, root: Path) -> TicketProgressFile:
        return TicketProgressFile(root / "docs" / "tickets" / TICKET)

    def _events(self, root: Path) -> List[str]:
        return self._progress(root).events()

    def test_a_ticket_with_no_progress_file_has_no_recorded_reason(self, tmp_path: Path) -> None:
        assert StartQueueLog(tmp_path).recorded(TICKET) == []

    def test_a_refusal_is_written_once_per_distinct_reason(self, tmp_path: Path) -> None:
        log = StartQueueLog(tmp_path)
        assert log.record_refusal(self._verdict(FIRST), True) == [FIRST]
        written = self._progress(tmp_path).path.read_bytes()
        assert log.record_refusal(self._verdict(FIRST), True) == []
        assert self._progress(tmp_path).path.read_bytes() == written
        assert log.record_refusal(self._verdict(SECOND), True) == [SECOND]
        assert self._events(tmp_path) == [HELD_PREFIX + FIRST, HELD_PREFIX + SECOND]

    def test_a_new_log_does_not_write_a_reason_recorded_before(self, tmp_path: Path) -> None:
        StartQueueLog(tmp_path).record_refusal(self._verdict(FIRST), True)
        written = self._progress(tmp_path).path.read_bytes()
        assert StartQueueLog(tmp_path).record_refusal(self._verdict(FIRST), True) == []
        assert self._progress(tmp_path).path.read_bytes() == written

    def test_only_the_new_reasons_of_a_verdict_are_written_in_the_order_of_the_verdict(self, tmp_path: Path) -> None:
        log = StartQueueLog(tmp_path)
        log.record_refusal(self._verdict(FIRST), True)
        third = "The team's cap of 2 tickets at once is reached."
        assert log.record_refusal(self._verdict(third, FIRST, SECOND), True) == [third, SECOND]
        assert log.recorded(TICKET) == [FIRST, third, SECOND]

    def test_reasons_that_differ_in_the_ticket_they_name_are_distinct(self, tmp_path: Path) -> None:
        log = StartQueueLog(tmp_path)
        other = "The prerequisite T1.04 is not done."
        log.record_refusal(self._verdict(FIRST), True)
        assert log.record_refusal(self._verdict(other), True) == [other]

    def test_the_reasons_are_read_back_oldest_first_past_other_events(self, tmp_path: Path) -> None:
        log = StartQueueLog(tmp_path)
        log.record_refusal(self._verdict(SECOND), True)
        self._progress(tmp_path).add_event("Wave 1 ended")
        log.record_refusal(self._verdict(FIRST), True)
        assert log.recorded(TICKET) == [SECOND, FIRST]

    def test_a_refusal_keeps_the_events_already_in_the_file(self, tmp_path: Path) -> None:
        progress = self._progress(tmp_path)
        progress.path.parent.mkdir(parents=True)
        progress.create()
        progress.add_event("Planned")
        StartQueueLog(tmp_path).record_refusal(self._verdict(FIRST), True)
        assert progress.events() == ["Planned", HELD_PREFIX + FIRST]

    def test_a_refusal_of_a_ticket_whose_plan_is_not_approved_writes_nothing(self, tmp_path: Path) -> None:
        assert StartQueueLog(tmp_path).record_refusal(self._verdict(FIRST), False) == []
        assert not self._progress(tmp_path).path.exists()

    @pytest.mark.parametrize("state", [StartState.READY, StartState.DONE, StartState.REVIEW])
    def test_a_verdict_that_holds_nothing_writes_nothing(self, tmp_path: Path, state: StartState) -> None:
        assert StartQueueLog(tmp_path).record_refusal(self._verdict(FIRST, state=state), True) == []
        assert not self._progress(tmp_path).path.exists()

    def test_the_start_of_a_build_run_is_one_event_stamped_now(self, tmp_path: Path) -> None:
        before = datetime.now(UTC).replace(microsecond=0)
        StartQueueLog(tmp_path).record_start(TICKET)
        assert self._events(tmp_path) == ["Build run started"]
        moments = self._progress(tmp_path).moments("Build run started")
        assert len(moments) == 1
        assert before <= moments[0] <= datetime.now(UTC) + timedelta(seconds=1)

    def test_the_start_of_a_build_run_is_no_recorded_reason(self, tmp_path: Path) -> None:
        log = StartQueueLog(tmp_path)
        log.record_refusal(self._verdict(FIRST), True)
        log.record_start(TICKET)
        assert log.recorded(TICKET) == [FIRST]
        assert self._events(tmp_path) == [HELD_PREFIX + FIRST, "Build run started"]
