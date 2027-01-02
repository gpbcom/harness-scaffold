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


class TestStamped:
    def test_an_absent_file_gives_nothing_and_is_not_created(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)

        assert file.stamped("Held by the start rule: ") == []
        assert not file.path.exists()

    def test_a_file_without_the_events_section_gives_nothing(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_assumptions(["Plan approved by nobody."])

        assert file.stamped("Plan approved") == []

    def test_each_event_that_starts_with_the_prefix_gives_its_time_and_text(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Plan approved by ana (lead).", MOMENT)
        file.add_event("The Plan approved by nobody.", MOMENT + timedelta(minutes=1))
        file.add_event("Build run started", MOMENT + timedelta(minutes=2))
        file.add_event("Plan approved", MOMENT + timedelta(minutes=3))

        assert file.stamped("Plan approved") == [
            (MOMENT, "Plan approved by ana (lead)."),
            (MOMENT + timedelta(minutes=3), "Plan approved"),
        ]

    def test_the_events_are_given_oldest_first(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Step two.", MOMENT + timedelta(hours=1))
        file.add_event("Step one.", MOMENT)

        assert file.stamped("Step") == [(MOMENT, "Step one."), (MOMENT + timedelta(hours=1), "Step two.")]

    def test_the_times_are_aware_utc_times(self, tmp_path: Path) -> None:
        file = TicketProgressFile(tmp_path)
        file.add_event("Step done.", datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone(timedelta(hours=2))))

        found = file.stamped("Step")

        assert found == [(MOMENT, "Step done.")]
        assert found[0][0].utcoffset() == timedelta(0)

    def test_an_event_whose_time_cannot_be_read_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        file = TicketProgressFile(tmp_path)
        file.path.write_text(
            "# Progress of T1.01\n\n## Events\n\n- yesterday Step done.\n- 2026-12-15T10:00:00Z Step done.\n",
            encoding="utf-8",
        )

        with caplog.at_level(logging.WARNING):
            found = file.stamped("Step")

        assert found == [(MOMENT, "Step done.")]
        assert [record.levelno for record in caplog.records] == [logging.WARNING]
