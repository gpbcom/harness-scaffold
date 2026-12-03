from __future__ import annotations

import dataclasses

import pytest

from bootstrap_harness.reports.lessons.lessons_page import LessonsPage
from bootstrap_harness.reports.lessons.models.exceptions import SELessonsPageUnreadable
from tests.harness.lessons.helpers import CLOSED, OPEN


class TestLessonsPage:
    def test_a_page_reads_back_as_the_lessons_it_was_written_from(self) -> None:
        page = LessonsPage()
        long = dataclasses.replace(CLOSED, number=2, what=("A very long account of what happened. " * 12).strip())
        text = page.render([long, OPEN])
        assert page.parse(text) == [OPEN, long]
        assert page.render(page.parse(text)) == text
        assert max(len(line) for line in text.splitlines()) <= LessonsPage.WIDTH

    def test_the_summary_lists_each_lesson_with_its_date_and_status(self) -> None:
        text = LessonsPage().render([OPEN, dataclasses.replace(CLOSED, number=2)])
        assert "| [L-01](#l-01) | 2026-12-03 | A check ran twice | 🔴 Open |" in text
        assert "| [L-02](#l-02) | 2026-12-03 | A check ran twice | 🟢 Closed |" in text
        assert "- **Fix:** None yet." in text
        assert "- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)" in text

    def test_an_id_used_twice_is_refused(self) -> None:
        text = (
            LessonsPage()
            .render([OPEN, dataclasses.replace(OPEN, number=2)])
            .replace("l-02", "l-01")
            .replace("L-02", "L-01")
        )
        with pytest.raises(SELessonsPageUnreadable, match="appear twice"):
            LessonsPage().parse(text)

    @pytest.mark.parametrize(
        ("old", "new", "message"),
        [
            ("- **Cause:**", "- **Reason:**", "parts unknown"),
            ("🔴 Open\n", "🟣 Pending\n", "unknown status"),
            ("- **Seen:**", "Seen:", "belongs to no part"),
        ],
    )
    def test_a_lesson_out_of_its_shape_is_refused(self, old: str, new: str, message: str) -> None:
        text = LessonsPage().render([OPEN])
        section = text.index("### ")
        broken = text[:section] + text[section:].replace(old, new, 1)
        with pytest.raises(SELessonsPageUnreadable, match=message):
            LessonsPage().parse(broken)
