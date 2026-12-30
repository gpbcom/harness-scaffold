from __future__ import annotations

import re
from pathlib import Path

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.lesson.page.page import LessonPageFile
from tests.module.rule.lesson.page.helpers import (
    a_closed_lesson,
    a_lesson,
    a_long_lesson,
    sample_lessons,
)


class TestRender:
    def test_a_page_with_no_lesson_says_so(self) -> None:
        page = LessonPageFile().render([])

        assert LessonPageFile.NO_LESSON in page.split("\n")
        assert "| ID | Date | Problem | Status |" not in page
        assert "{{icon:" not in page

    def test_a_page_opens_with_the_filled_template(self) -> None:
        template = (AppConfigFile().templates() / LessonPageFile.TEMPLATE).read_text(encoding="utf-8")

        page = LessonPageFile().render([])

        assert page.startswith(DocumentIcons().fill(template).rstrip("\n") + "\n")

    def test_one_lesson_appears_in_the_summary_and_in_its_section(self) -> None:
        file = LessonPageFile()
        label = file.status_label(LessonStatus.CLOSED)
        icon = DocumentIcons().icon(LessonPageFile.STATUS_ICONS[LessonStatus.CLOSED])

        lines = file.render([a_closed_lesson(1)]).split("\n")

        assert f"| [L-01](#l-01) | 2026-12-29 | Problem number 1 | {label} |" in lines
        assert f'### <a id="l-01"></a>{icon} L-01: Problem number 1' in lines
        assert f"- **Status:** {label}" in lines
        assert "- **Seen:** While a ticket ran." in lines
        assert "- **What happened:** A check was skipped." in lines
        assert "- **Cause:** No rule asked for it." in lines
        assert "- **Fix:** The check runs again." in lines
        assert "- **Test:** `tests/test_check.py`" in lines
        assert "- **Rule:** `RULE-1`, `RULE-2`" in lines
        assert LessonPageFile.NO_LESSON not in lines

    def test_the_lessons_are_sorted_by_number(self) -> None:
        page = LessonPageFile().render([a_lesson(12), a_lesson(2), a_lesson(1)])

        assert re.findall(r"^### .*(L-\d+):", page, re.MULTILINE) == ["L-01", "L-02", "L-12"]
        assert re.findall(r"^\| \[(L-\d+)\]", page, re.MULTILINE) == ["L-01", "L-02", "L-12"]

    def test_a_lesson_without_tests_or_rules_has_no_test_nor_rule_bullet(self) -> None:
        page = LessonPageFile().render([a_lesson(1)])

        assert "- **Test:**" not in page
        assert "- **Rule:**" not in page

    def test_an_empty_fix_is_written_as_no_fix(self) -> None:
        page = LessonPageFile().render([a_lesson(1)])

        assert f"- **Fix:** {LessonPageFile.NO_FIX}" in page.split("\n")

    def test_the_bullets_wrap_at_the_width_without_breaking_a_word(self) -> None:
        lesson = a_long_lesson(1)

        page = LessonPageFile().render([lesson])

        section = page[page.index("- **Status:**") :].rstrip("\n").split("\n")
        assert all(len(line) <= LessonPageFile.WIDTH_COLS for line in section)
        assert all(line.startswith(("- **", "  ")) for line in section)
        words = " ".join(section).split()
        assert set(lesson.cause.split()) <= set(words)
        assert {f"`{test}`," for test in lesson.tests[:-1]} <= set(words)

    def test_a_word_longer_than_the_width_stays_whole(self) -> None:
        word = "a-hyphenated-" * 12 + "word"

        page = LessonPageFile().render([a_lesson(1, cause=f"Because of {word} here.")])

        assert word in page.split()

    def test_the_white_space_of_a_part_is_made_single(self) -> None:
        page = LessonPageFile().render([a_lesson(1, cause="No   rule\n\tasked for it.")])

        assert "- **Cause:** No rule asked for it." in page.split("\n")

    def test_the_same_lessons_give_the_same_text(self) -> None:
        file = LessonPageFile()

        page = file.render(sample_lessons())

        assert file.render(sample_lessons()) == page
        assert file.render(list(reversed(sample_lessons()))) == page
        assert "\r" not in page
        assert page.endswith("\n")
        assert not page.endswith("\n\n")

    def test_writing_twice_gives_the_same_bytes_with_line_feeds_only(self, tmp_path: Path) -> None:
        file = LessonPageFile()
        path = tmp_path / "docs" / "lessons.md"

        file.write(path, sample_lessons())
        first = path.read_bytes()
        file.write(path, sample_lessons())

        assert path.read_bytes() == first
        assert first == file.render(sample_lessons()).encode("utf-8")
        assert b"\r" not in first

    def test_a_written_page_is_read_back(self, tmp_path: Path) -> None:
        file = LessonPageFile()
        path = tmp_path / "lessons.md"

        file.write(path, sample_lessons())

        assert file.read(path) == sample_lessons()

    def test_every_heading_starts_with_an_icon_of_the_list(self) -> None:
        page = LessonPageFile().render(sample_lessons())

        headings = [line for line in page.split("\n") if line.startswith("#")]
        texts = [re.sub(r'<a id="[^"]*"></a>', "", line.lstrip("#").strip()) for line in headings]
        icons = tuple(DocumentIcons().every_icon())
        assert len(headings) >= 7
        assert [text for text in texts if not text.startswith(icons)] == []

    @pytest.mark.parametrize(
        ("status", "name", "word"),
        [
            (LessonStatus.OPEN, "not-started", "Open"),
            (LessonStatus.WORKED_AROUND, "warning", "Worked around"),
            (LessonStatus.CLOSED, "done", "Closed"),
            (LessonStatus.BY_DESIGN, "information", "By design"),
        ],
    )
    def test_a_status_label_is_the_icon_of_the_list_then_the_word(
        self, status: LessonStatus, name: str, word: str
    ) -> None:
        assert LessonPageFile.STATUS_ICONS[status] == name
        assert LessonPageFile.STATUS_WORDS[status] == word
        assert LessonPageFile().status_label(status) == f"{DocumentIcons().icon(name)} {word}"

    @pytest.mark.parametrize("status", list(LessonStatus))
    def test_the_status_table_of_the_template_names_each_label(self, status: LessonStatus) -> None:
        template = (AppConfigFile().templates() / LessonPageFile.TEMPLATE).read_text(encoding="utf-8")

        filled = DocumentIcons().fill(template)

        assert f"| {LessonPageFile().status_label(status)} |" in filled

    def test_reading_a_missing_page_gives_no_lesson_and_creates_nothing(self, tmp_path: Path) -> None:
        path = tmp_path / "docs" / "lessons.md"

        assert LessonPageFile().read(path) == []
        assert list(tmp_path.iterdir()) == []
