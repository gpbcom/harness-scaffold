from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import List

from hscaffold.module.ticket.progress.progress import TicketProgressFile

MOMENT = datetime(2026, 12, 15, 10, 0, 0, tzinfo=UTC)


def a_file(tmp_path: Path) -> TicketProgressFile:
    folder = tmp_path / "T5.09"
    folder.mkdir()
    return TicketProgressFile(folder)


def lines_of(file: TicketProgressFile) -> List[str]:
    return file.path.read_text(encoding="utf-8").splitlines()


class TestTicketProgressFileFollowUps:
    def test_follow_ups_are_empty_when_the_file_is_absent(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        assert file.follow_ups() == []
        assert not file.path.exists()

    def test_the_section_is_written_after_events(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_event("Started.", MOMENT)
        file.add_follow_ups(["Rename the helper."])
        lines = lines_of(file)
        follow_up = next(index for index, line in enumerate(lines) if "Follow-ups" in line)
        event = next(index for index, line in enumerate(lines) if "Events" in line)
        assert follow_up > event
        assert lines[-1] == "- Rename the helper."

    def test_follow_ups_read_back(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_follow_ups(["One.", "Two."])
        assert file.follow_ups() == ["One.", "Two."]

    def test_a_follow_up_is_never_added_twice(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_follow_ups(["One.", "One."])
        file.add_follow_ups(["One.", "Two."])
        assert file.follow_ups() == ["One.", "Two."]

    def test_a_line_break_becomes_a_space(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_follow_ups(["First line\nsecond line"])
        assert file.follow_ups() == ["First line second line"]

    def test_the_assumptions_and_events_stay_as_they_were(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_event("Started.", MOMENT)
        file.add_follow_ups(["One."])
        assert file.assumptions() == ["first"]
        assert file.events() == ["Started."]

    def test_an_event_added_later_keeps_the_follow_ups(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_event("Started.", MOMENT)
        file.add_follow_ups(["One."])
        file.add_event("Stopped.", MOMENT)
        assert file.follow_ups() == ["One."]
        assert file.events() == ["Started.", "Stopped."]

    def test_the_heading_carries_the_follow_ups_icon(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_follow_ups(["One."])
        assert "## 🔜 Follow-ups" in lines_of(file)
        assert TicketProgressFile.FOLLOW_UPS == "## Follow-ups"
        assert TicketProgressFile.FOLLOW_UPS_ENTRY == "follow-ups"
