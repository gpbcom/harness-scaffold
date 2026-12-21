from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import List

from hscaffold.module.ticket.progress.progress import TicketProgressFile

MOMENT = datetime(2026, 12, 15, 10, 0, 0, tzinfo=UTC)


def a_file(tmp_path: Path) -> TicketProgressFile:
    folder = tmp_path / "T5.30"
    folder.mkdir()
    return TicketProgressFile(folder)


def lines_of(file: TicketProgressFile) -> List[str]:
    return file.path.read_text(encoding="utf-8").splitlines()


class TestProgressIcons:
    def test_a_new_file_gets_the_icons_of_its_title_and_sections(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_event("Started.", MOMENT)
        lines = lines_of(file)

        assert lines[0] == "# 🎫 Progress of T5.30"
        assert "## 🧐 Assumptions" in lines
        assert "## 📆 Events" in lines

    def test_a_file_written_before_the_icons_is_extended_in_place(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.path.write_text(
            "# Progress of T5.30\n\n## Assumptions\n\n- old\n\n## Events\n\n- 2026-12-15T09:00:00Z Old.\n",
            encoding="utf-8",
        )
        file.add_assumptions(["new"])
        file.add_event("Started.", MOMENT)
        lines = lines_of(file)

        assert lines[0] == "# Progress of T5.30"
        assert lines.count("## Assumptions") == 1
        assert lines.count("## Events") == 1
        assert not any("🧐" in line or "📆" in line for line in lines)
        assert file.assumptions() == ["old", "new"]
        assert file.events() == ["Old.", "Started."]

    def test_a_file_with_icons_is_extended_without_a_second_section(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)
        file.add_assumptions(["first"])
        file.add_assumptions(["second"])
        lines = lines_of(file)

        assert sum(line.endswith("Assumptions") for line in lines) == 1
        assert file.assumptions() == ["first", "second"]
