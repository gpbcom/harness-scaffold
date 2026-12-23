from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.efficiency.parsing.document_reader import DocumentReader
from bootstrap_harness.reports.efficiency.parsing.event_reader import EventReader
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText

ROW = "| 2026-12-01 10:00 | Plan written | coordinator | ✅ |"
OTHER_ROW = "| 2026-12-01 11:00 | Plan approved | 👤 person | ✅ |"
TABLE = f"| Time | Event | By | Result |\n| --- | --- | --- | --- |\n{ROW}\n{OTHER_ROW}\n"
EVENT_HEADINGS = ["## 📆 Events", "## 📝 Events", "## Events"]
FOLLOW_UP_HEADINGS = ["## 🔜 Follow-ups", "## Follow-ups"]
ASSUMPTION_HEADINGS = ["## 🧐 Assumptions accepted", "## Assumptions accepted"]


class TestIconSections:
    @pytest.mark.parametrize("heading", EVENT_HEADINGS)
    @pytest.mark.parametrize("asked", ["Events", "📝 Events"])
    def test_the_events_section_is_found_under_each_heading(self, heading: str, asked: str) -> None:
        text = f"# T\n\n{heading}\n\n{TABLE}\n## Next\n\nother\n"
        body = ProgressText().section(text, asked)
        assert ROW in body
        assert "other" not in body

    @pytest.mark.parametrize("heading", FOLLOW_UP_HEADINGS)
    @pytest.mark.parametrize("asked", ["Follow-ups", "🔜 Follow-ups"])
    def test_the_follow_ups_section_is_found_under_each_heading(self, heading: str, asked: str) -> None:
        text = f"# T\n\n{heading}\n\nbody here\n\n## Next\n\nother\n"
        assert ProgressText().section(text, asked).strip() == "body here"

    @pytest.mark.parametrize("heading", EVENT_HEADINGS)
    def test_the_events_are_the_same_rows_under_each_heading(self, heading: str) -> None:
        rows: List[Dict[str, str]] = EventReader().events(f"# T\n\n{heading}\n\n{TABLE}")
        assert [row["event"] for row in rows] == ["Plan written", "Plan approved"]
        assert rows[0] == {"time": "2026-12-01 10:00", "event": "Plan written", "by": "coordinator", "result": "✅"}

    @pytest.mark.parametrize("heading", FOLLOW_UP_HEADINGS)
    def test_the_follow_ups_are_counted_under_either_heading(self, heading: str) -> None:
        text = f"# T\n\n{heading}\n\n| File | Why |\n| --- | --- |\n| .claude/a.py | x |\n| src/b.py | y |\n"
        assert EventReader().follow_ups(text) == (2, 1)

    @pytest.mark.parametrize("heading", ASSUMPTION_HEADINGS)
    def test_the_assumptions_are_counted_under_either_heading(self, heading: str) -> None:
        text = f"**Verdict:** approved\n\n{heading}\n\n- one\n- two\n\n## Follow-ups\n\n- three\n"
        review = DocumentReader().review(text)
        assert review["assumptions"] == 2
        assert review["follow_ups"] == 1

    @pytest.mark.parametrize("asked", ["Events", "Follow-ups", "Assumptions accepted"])
    def test_an_absent_section_gives_an_empty_body(self, asked: str) -> None:
        assert ProgressText().section("# T\n\n## Other\n\ntext\n", asked) == ""
