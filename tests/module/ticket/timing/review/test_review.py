from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime, timedelta
from io import StringIO
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import (
    SETicketTimingError,
    SETicketTimingReviewNoTicket,
    SETicketTimingReviewNotStarted,
    SETicketTimingReviewRunning,
)
from hscaffold.module.ticket.timing.review.review import TicketReviewTimer

MOMENT = datetime(2026, 12, 15, 10, 0, 0, tzinfo=UTC)
TICKET = "T1.01"


def a_timer(root: Path) -> Tuple[TicketReviewTimer, List[datetime], StringIO]:
    (root / "docs" / "tickets" / TICKET).mkdir(parents=True)
    now = [MOMENT]
    output = StringIO()
    console = TerminalConsole(ModeProbe(plain=True, stdout=output))
    return TicketReviewTimer(root, console=console, clock=lambda: now[0]), now, output


def progress_of(timer: TicketReviewTimer) -> TicketProgressFile:
    return TicketProgressFile(timer.folder(TICKET))


class TestTicketReviewTimer:
    def test_it_is_a_ticket_flow(self) -> None:
        assert issubclass(TicketReviewTimer, TicketFlow)

    def test_the_texts_are_the_pinned_ones(self) -> None:
        assert TicketReviewTimer.STARTED_EVENT == "Code review started."
        assert TicketReviewTimer.ENDED_PREFIX == "Code review ended"
        assert TicketReviewTimer.ENDED_EVENT == "Code review ended after {duration} ({seconds} s)."
        assert TicketReviewTimer.STARTED_TEXT == "Review timer of {ticket} started."
        assert TicketReviewTimer.ENDED_TEXT == "Review of {ticket} took {duration}."
        assert TicketReviewTimer.USAGE_TEXT == "Give exactly one of --start and --end."

    def test_begin_writes_the_started_event_at_the_time_of_the_clock(self, tmp_path: Path) -> None:
        timer, _, _ = a_timer(tmp_path)
        timer.begin(TICKET)
        assert progress_of(timer).events() == [TicketReviewTimer.STARTED_EVENT]
        assert progress_of(timer).moments(TicketReviewTimer.STARTED_EVENT) == [MOMENT]

    def test_the_default_clock_is_the_utc_clock(self, tmp_path: Path) -> None:
        (tmp_path / "docs" / "tickets" / TICKET).mkdir(parents=True)
        timer = TicketReviewTimer(tmp_path)
        before = datetime.now(UTC).replace(microsecond=0)
        timer.begin(TICKET)
        after = datetime.now(UTC)
        assert before <= progress_of(timer).moments(TicketReviewTimer.STARTED_EVENT)[0] <= after

    @pytest.mark.parametrize(
        ("seconds", "duration"),
        [(754, "00:12:34"), (5, "00:00:05"), (3661, "01:01:01"), (90000, "25:00:00")],
    )
    def test_end_returns_the_seconds_and_writes_them_with_the_duration(
        self, tmp_path: Path, seconds: int, duration: str
    ) -> None:
        timer, now, _ = a_timer(tmp_path)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=seconds)
        assert timer.end(TICKET) == seconds
        assert progress_of(timer).events() == [
            TicketReviewTimer.STARTED_EVENT,
            f"Code review ended after {duration} ({seconds} s).",
        ]

    def test_end_without_a_begin_is_refused(self, tmp_path: Path) -> None:
        timer, _, _ = a_timer(tmp_path)
        with pytest.raises(SETicketTimingReviewNotStarted):
            timer.end(TICKET)
        assert progress_of(timer).events() == []

    def test_end_twice_is_refused(self, tmp_path: Path) -> None:
        timer, now, _ = a_timer(tmp_path)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=60)
        timer.end(TICKET)
        now[0] = MOMENT + timedelta(seconds=120)
        with pytest.raises(SETicketTimingReviewNotStarted):
            timer.end(TICKET)

    def test_begin_twice_is_refused(self, tmp_path: Path) -> None:
        timer, now, _ = a_timer(tmp_path)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=60)
        with pytest.raises(SETicketTimingReviewRunning):
            timer.begin(TICKET)
        assert progress_of(timer).events() == [TicketReviewTimer.STARTED_EVENT]

    def test_a_second_review_is_timed_apart(self, tmp_path: Path) -> None:
        timer, now, _ = a_timer(tmp_path)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=754)
        assert timer.end(TICKET) == 754
        now[0] = MOMENT + timedelta(seconds=1000)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=1060)
        assert timer.end(TICKET) == 60
        assert progress_of(timer).events()[-1] == "Code review ended after 00:01:00 (60 s)."

    @pytest.mark.parametrize("method", ["begin", "end"])
    def test_an_absent_ticket_folder_is_refused(self, tmp_path: Path, method: str) -> None:
        timer = TicketReviewTimer(tmp_path)
        with pytest.raises(SETicketTimingReviewNoTicket):
            getattr(timer, method)(TICKET)
        assert not timer.folder(TICKET).exists()

    def test_time_with_start_alone_starts_and_prints_it(self, tmp_path: Path) -> None:
        timer, _, output = a_timer(tmp_path)
        assert asyncio.run(timer.time(TICKET, True, False)) == ExitCode.SUCCESS
        assert progress_of(timer).events() == [TicketReviewTimer.STARTED_EVENT]
        assert TicketReviewTimer.STARTED_TEXT.format(ticket=TICKET) in output.getvalue()

    def test_time_with_end_alone_ends_and_prints_the_duration(self, tmp_path: Path) -> None:
        timer, now, output = a_timer(tmp_path)
        timer.begin(TICKET)
        now[0] = MOMENT + timedelta(seconds=754)
        assert asyncio.run(timer.time(TICKET, False, True)) == ExitCode.SUCCESS
        assert progress_of(timer).events()[-1] == "Code review ended after 00:12:34 (754 s)."
        assert TicketReviewTimer.ENDED_TEXT.format(ticket=TICKET, duration="00:12:34") in output.getvalue()

    @pytest.mark.parametrize(("start", "end"), [(True, True), (False, False)])
    def test_time_with_both_or_neither_is_a_usage_error(self, tmp_path: Path, start: bool, end: bool) -> None:
        timer, _, output = a_timer(tmp_path)
        assert asyncio.run(timer.time(TICKET, start, end)) == ExitCode.USAGE
        assert TicketReviewTimer.USAGE_TEXT in output.getvalue()
        assert progress_of(timer).events() == []

    def test_time_fails_and_prints_the_message_of_a_timing_error(self, tmp_path: Path) -> None:
        timer, _, output = a_timer(tmp_path)
        with pytest.raises(SETicketTimingError) as raised:
            timer.end(TICKET)
        assert asyncio.run(timer.time(TICKET, False, True)) == ExitCode.FAILURE
        assert raised.value.cause in output.getvalue()
        assert raised.value.action in output.getvalue()
