"""``progress.py event`` and ``review`` write the event rows the scribe wrote by hand (TKT-10, LV-P0-09, LV-P0-15).

In P0 the scribe, a haiku agent, spent 136 steps and 56 million tokens appending rows to the 📆 Events table. The
command writes the same rows, timed, and never twice (TKT-23); ``review`` records the person's code review (TKT-18).
"""

from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.progress.records.helpers import PROGRESS, events, progress


class TestProgressEvents:
    def _rows(self, text: str) -> List[str]:
        return [line for line in text.splitlines() if line.startswith("| 20")]

    def _add(self, path: Path, step: str) -> None:
        result = progress(path, "event", "--step", step, "--result", "✅", "--at", "2026-11-28 10:00")
        assert result.returncode == 0, result.stderr

    @pytest.mark.parametrize("heading", ["## 📝 Events", "## Events", "## 📆 Events"])
    def test_rows_go_under_the_events_heading_a_page_already_holds(self, tmp_path: Path, heading: str) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS.replace("## 📝 Events", heading), encoding="utf-8")
        self._add(path, "Verify 1")
        text = path.read_text(encoding="utf-8")
        assert text.count("Events\n") == 1
        assert text.count(heading + "\n") == 1
        assert text.count("\n## ") == 2
        assert "| 2026-11-28 10:00 | Verify 1 | workflow | ✅ |" in text.split(heading, 1)[1].split("\n## ", 1)[0]

    @pytest.mark.parametrize("following", ["## 🔜 Follow-ups", "## Follow-ups", "<!-- timings -->", "## ⏱️ Timings"])
    def test_a_new_section_goes_before_what_follows_the_events(self, tmp_path: Path, following: str) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text("# 🎫 T9.08: Progress\n\n" + following + "\n\ntext\n", encoding="utf-8")
        self._add(path, "Plan approved")
        text = path.read_text(encoding="utf-8")
        assert text.count("## 📆 Events") == 1
        assert text.index("## 📆 Events") < text.index("Plan approved") < text.index(following)

    def test_the_same_rows_added_twice_change_nothing(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        self._add(path, "Verify 1")
        once = path.read_text(encoding="utf-8")
        self._add(path, "Verify 1")
        assert path.read_text(encoding="utf-8") == once

    def test_a_step_is_appended_to_the_events_table_with_its_time(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        result = progress(
            path, "event", "--step", "Verify 1", "--by", "verifier", "--result", "✅ passed", "--at", "2026-11-28 10:00"
        )
        assert result.returncode == 0, result.stderr
        assert events(path)[-1] == "| 2026-11-28 10:00 | Verify 1 | verifier | ✅ passed |"
        assert "## 🔜 Follow-ups" in path.read_text(encoding="utf-8").split(events(path)[-1], 1)[1]

    def test_the_same_row_twice_is_written_once(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        for _ in range(2):
            result = progress(path, "event", "--step", "Verify 1", "--result", "✅ passed", "--at", "2026-11-28 10:00")
        assert result.stdout.strip() == "already recorded"
        assert len(events(path)) == 2

    def test_the_rows_the_workflows_note_are_written_in_order_with_the_current_time(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        rows = ["| Wave 1: 2 of 2 tasks done | workers | ✅ |", "| Integrate (Waves) | integrator | ✅ 2 integrated |"]
        result = progress(path, "event", "--row", rows[0], "--row", rows[1])
        assert result.returncode == 0, result.stderr
        written = events(path)[1:]
        assert [line.split(" | ", 1)[1] for line in written] == [row.removeprefix("| ") for row in rows]
        assert all(re.match(r"^\| \d{4}-\d\d-\d\d \d\d:\d\d \| ", line) for line in written)

    def test_a_progress_file_without_an_events_table_gets_one_before_its_follow_ups(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text("# T9.08: Progress\n\n## 🔜 Follow-ups\n\n| File | What to change |\n", encoding="utf-8")
        progress(
            path, "event", "--step", "Plan approved", "--by", "👤 person", "--result", "🟢", "--at", "2026-11-28 10:00"
        )
        text = path.read_text(encoding="utf-8")
        assert text.index("## 📆 Events") < text.index("| 2026-11-28 10:00 | Plan approved |") < text.index("## 🔜")
        assert "| Time | Event | By | Result |" in text

    def test_a_missing_progress_file_is_made(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        progress(path, "event", "--step", "Plan written", "--result", "⏳", "--at", "2026-11-28 10:00")
        text = path.read_text(encoding="utf-8")
        assert text.startswith("# 🎫 T9.08: Progress\n")
        assert "## 📆 Events" in text
        assert "## 📝 Events" not in text
        assert self._rows(text) == ["| 2026-11-28 10:00 | Plan written | workflow | ⏳ |"]

    def test_a_pipe_in_a_result_never_breaks_the_table(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        progress(path, "event", "--step", "Stopped", "--result", "❌ a | b", "--at", "2026-11-28 10:00")
        assert events(path)[-1] == "| 2026-11-28 10:00 | Stopped | workflow | ❌ a \\| b |"

    @pytest.mark.parametrize(
        "args", [("event", "--step", "Verify 1"), ("event",), ("review",), ("review", "--start", "--end")]
    )
    def test_an_incomplete_command_is_refused(self, tmp_path: Path, args: List[str]) -> None:
        result = progress(tmp_path / "PROGRESS.md", *args)
        assert result.returncode == 2
        assert not (tmp_path / "PROGRESS.md").exists()
