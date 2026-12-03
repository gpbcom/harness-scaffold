"""``progress.py review`` records the person's code review, its start and its end (TKT-18, LV-P0-15).

The P0 report could not tell the person's review time from the time they waited: the code review waits of 2 to 4
minutes were approvals under a standing order. The two events give the next report the time the review took.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.progress.records.helpers import PROGRESS, events, progress


class TestProgressReview:
    def test_the_start_and_the_end_of_the_code_review_are_recorded_once_each(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        for flag in ("--start", "--start", "--end", "--end"):
            assert progress(path, "review", flag).returncode == 0
        rows = events(path)[1:]
        assert [row.split(" | ")[1:] for row in rows] == [
            ["Code review started by the person", "👤 person", "👀 |"],
            ["Code review ended by the person", "👤 person", "✅ |"],
        ]

    def test_a_second_review_after_a_change_is_recorded_again(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS, encoding="utf-8")
        for flag in ("--start", "--end", "--start"):
            progress(path, "review", flag)
        assert [row.split(" | ")[1] for row in events(path)[1:]] == [
            "Code review started by the person",
            "Code review ended by the person",
            "Code review started by the person",
        ]
