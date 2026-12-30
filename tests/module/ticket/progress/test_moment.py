from __future__ import annotations

# Standard library imports
import logging
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.progress.progress import TicketProgressFile

MOMENT = datetime(2026, 12, 15, 10, 0, 0, tzinfo=UTC)


class TestTicketProgressFileMoments:
    def test_an_absent_file_has_no_moment(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        assert file.moments("Code review") == []
        assert not file.path.exists()

    def test_a_file_without_the_events_section_has_no_moment(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_assumptions(["Code review started."])
        assert file.moments("Code review") == []

    def test_the_moments_are_those_of_the_events_that_start_with_the_prefix(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Code review started.", MOMENT)
        file.add_event("Code review ended after 00:01:00 (60 s).", MOMENT + timedelta(minutes=1))
        file.add_event("The Code review started.", MOMENT + timedelta(minutes=2))
        file.add_event("Code review started.", MOMENT + timedelta(minutes=3))
        assert file.moments("Code review started.") == [MOMENT, MOMENT + timedelta(minutes=3)]
        assert file.moments("Code review ended") == [MOMENT + timedelta(minutes=1)]

    def test_a_prefix_no_event_starts_with_gives_no_moment(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Code review started.", MOMENT)
        assert file.moments("review") == []

    def test_the_moments_are_given_oldest_first(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Step done.", MOMENT + timedelta(hours=1))
        file.add_event("Step done.", MOMENT)
        assert file.moments("Step") == [MOMENT, MOMENT + timedelta(hours=1)]

    def test_the_moments_are_aware_utc_times(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Step done.", datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone(timedelta(hours=2))))
        found = file.moments("Step")
        assert found == [MOMENT]
        assert found[0].utcoffset() == timedelta(0)

    def test_an_event_whose_time_cannot_be_read_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        file = TicketProgressFile(tmp_path)
        file.path.write_text(
            "# Progress of T1.01\n\n## Events\n\n- yesterday Step done.\n- 2026-12-15T10:00:00Z Step done.\n",
            encoding="utf-8",
        )
        with caplog.at_level(logging.WARNING):
            found = file.moments("Step")
        assert found == [MOMENT]
        assert [record.levelno for record in caplog.records] == [logging.WARNING]
