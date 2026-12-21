from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.progress.progress import TicketProgressFile

MOMENT = datetime(2026, 12, 15, 10, 0, 0, tzinfo=UTC)


def a_file(tmp_path: Path) -> TicketProgressFile:
    folder = tmp_path / "T5.06"
    folder.mkdir()
    return TicketProgressFile(folder)


def lines_of(file: TicketProgressFile) -> List[str]:
    return file.path.read_text(encoding="utf-8").splitlines()


class TestTicketProgressFile:
    def test_the_path_is_progress_md_in_the_folder(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        assert file.path == tmp_path / "T5.06" / "PROGRESS.md"
        assert file.folder == tmp_path / "T5.06"

    def test_create_writes_only_the_header_line(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.create()
        assert file.path.read_bytes() == "# 🎫 Progress of T5.06\n".encode()

    def test_create_leaves_an_existing_file_byte_for_byte(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.path.write_bytes(b"mine\r\nno newline")
        file.create()
        assert file.path.read_bytes() == b"mine\r\nno newline"

    def test_the_lists_are_empty_when_the_file_is_absent(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        assert file.assumptions() == []
        assert file.events() == []
        assert not file.path.exists()

    def test_the_lists_are_empty_when_the_sections_are_absent(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.create()
        assert file.assumptions() == []
        assert file.events() == []

    def test_assumptions_are_written_under_their_section_and_read_back(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first", "second"])
        lines = lines_of(file)
        assert lines[0] == "# 🎫 Progress of T5.06"
        assert "## 🧐 Assumptions" in lines
        start = lines.index("## 🧐 Assumptions")
        assert lines[start + 1 :][:3].count("- first") == 1
        assert "- second" in lines
        assert file.assumptions() == ["first", "second"]

    def test_later_assumptions_keep_the_earlier_ones(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_assumptions(["second"])
        assert file.assumptions() == ["first", "second"]

    def test_an_assumption_is_never_added_twice(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_assumptions(["first", "second"])
        assert file.assumptions() == ["first", "second"]
        assert lines_of(file).count("- first") == 1

    def test_an_empty_list_writes_nothing(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions([])
        assert not file.path.exists()
        file.create()
        before = file.path.read_bytes()
        file.add_assumptions([])
        assert file.path.read_bytes() == before

    def test_a_line_break_inside_an_assumption_becomes_a_space(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["one\ntwo"])
        assert "- one two" in lines_of(file)
        assert file.assumptions() == ["one two"]

    def test_an_event_is_written_with_its_utc_time(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_event("Plan approved.", MOMENT)
        lines = lines_of(file)
        assert "## 📆 Events" in lines
        assert "- 2026-12-15T10:00:00Z Plan approved." in lines

    def test_a_moment_in_another_zone_is_written_in_utc(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        zone = timezone(timedelta(hours=2))
        file.add_event("Started.", datetime(2026, 12, 15, 12, 0, 0, tzinfo=zone))
        assert "- 2026-12-15T10:00:00Z Started." in lines_of(file)

    def test_events_are_read_back_oldest_first_without_their_time(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_event("first", MOMENT)
        file.add_event("second", datetime(2026, 12, 15, 11, 0, 0, tzinfo=UTC))
        lines = lines_of(file)
        assert lines.index("- 2026-12-15T10:00:00Z first") < lines.index("- 2026-12-15T11:00:00Z second")
        assert file.events() == ["first", "second"]

    def test_an_event_without_a_moment_is_stamped_now(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        before = datetime.now(UTC).replace(microsecond=0)
        file.add_event("now")
        line = next(item for item in lines_of(file) if item.endswith(" now"))
        stamp = datetime.strptime(line[2:22], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        assert before <= stamp <= datetime.now(UTC)
        assert file.events() == ["now"]

    @pytest.mark.parametrize("assumptions_first", [True, False])
    def test_assumptions_stay_before_events_whichever_is_written_first(
        self, tmp_path: Path, assumptions_first: bool
    ) -> None:
        file = a_file(tmp_path)
        if assumptions_first:
            file.add_assumptions(["a"])
            file.add_event("e", MOMENT)
        else:
            file.add_event("e", MOMENT)
            file.add_assumptions(["a"])
        lines = lines_of(file)
        assert lines.index("## 🧐 Assumptions") < lines.index("## 📆 Events")
        assert lines.index("- a") < lines.index("- 2026-12-15T10:00:00Z e")
        assert file.assumptions() == ["a"]
        assert file.events() == ["e"]

    def test_text_a_person_added_elsewhere_is_kept(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["a"])
        text = file.path.read_text(encoding="utf-8") + "\n## Notes\n\nMy own note.\n"
        file.path.write_text(text, encoding="utf-8")
        file.add_assumptions(["b"])
        file.add_event("e", MOMENT)
        content = file.path.read_text(encoding="utf-8")
        assert "## Notes\n\nMy own note.\n" in content
        assert file.assumptions() == ["a", "b"]
        assert file.events() == ["e"]

    def test_the_bytes_end_with_a_line_feed_and_hold_no_carriage_return(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.path.write_bytes(b"# Progress of T5.06\r\n\r\n## Assumptions\r\n\r\n- old\r\n")
        file.add_assumptions(["new"])
        file.add_event("e", MOMENT)
        data = file.path.read_bytes()
        assert data.endswith(b"\n")
        assert b"\r" not in data
        assert file.assumptions() == ["old", "new"]
