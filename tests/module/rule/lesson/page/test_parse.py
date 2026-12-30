from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.rule.lesson.exception import SERuleLessonPageUnreadableError
from hscaffold.module.rule.lesson.page.page import LessonPageFile
from tests.module.rule.lesson.page.helpers import (
    a_closed_lesson,
    a_lesson,
    replaced,
    sample_lessons,
    without_line,
)


class TestParse:
    def _faulty_page(self, fault: str) -> str:
        file = LessonPageFile()
        page = file.render([a_closed_lesson(1)])
        status = f"- **Status:** {file.status_label(LessonStatus.CLOSED)}"
        cause = "- **Cause:** No rule asked for it."
        match fault:
            case "unknown-status":
                return replaced(page, status, status.replace("Closed", "Forgotten"))
            case "stray-line":
                return replaced(page, cause, f"{cause}\nA stray line.")
            case "unknown-part":
                return replaced(page, cause, f"{cause}\n- **Mood:** Gloomy.")
            case "repeated-part":
                return replaced(page, cause, f"{cause}\n{cause}")
            case "anchor":
                return replaced(page, '<a id="l-01"></a>', '<a id="l-09"></a>')
            case "no-summary-row":
                return without_line(page, "| [L-01]")
            case _:
                return replaced(page, "| 2026-12-29 |", "| 2026-02-30 |")

    def _subjects(self, page: str, kind: FindingKind) -> List[str]:
        findings = LessonPageFile().findings(page, "docs/lessons.md")
        return [finding.subject for finding in findings if finding.kind == kind and finding.subject]

    def test_a_rendered_page_is_read_back_as_the_same_lessons(self) -> None:
        file = LessonPageFile()

        assert file.parse(file.render(sample_lessons())) == sample_lessons()

    def test_a_page_with_no_lesson_is_read_as_none(self) -> None:
        file = LessonPageFile()

        assert file.parse(file.render([])) == []

    @pytest.mark.parametrize("count", [0, 4])
    def test_a_rendered_page_has_no_finding(self, count: int) -> None:
        file = LessonPageFile()

        assert file.findings(file.render(sample_lessons()[:count]), "docs/lessons.md") == []

    def test_an_id_used_twice_is_named_once(self) -> None:
        page = LessonPageFile().render([a_lesson(3), a_lesson(3)])

        assert self._subjects(page, FindingKind.LESSON_ID_REPEATED) == ["L-03"]
        with pytest.raises(SERuleLessonPageUnreadableError):
            LessonPageFile().parse(page)

    def test_a_lesson_without_its_cause_is_named_with_the_part(self) -> None:
        file = LessonPageFile()
        page = without_line(file.render([a_lesson(1)]), "- **Cause:**")

        assert self._subjects(page, FindingKind.LESSON_PART_MISSING) == ["L-01: Cause"]
        with pytest.raises(SERuleLessonPageUnreadableError):
            file.parse(page)

    @pytest.mark.parametrize("part", ["Test", "Rule"])
    def test_a_closed_lesson_without_its_proof_is_named_with_the_part(self, part: str) -> None:
        file = LessonPageFile()
        page = without_line(file.render([a_closed_lesson(1)]), f"- **{part}:**")

        assert self._subjects(page, FindingKind.LESSON_PART_MISSING) == [f"L-01: {part}"]
        with pytest.raises(SERuleLessonPageUnreadableError):
            file.parse(page)

    @pytest.mark.parametrize(
        "fault",
        [
            "unknown-status",
            "stray-line",
            "unknown-part",
            "repeated-part",
            "anchor",
            "no-summary-row",
            "refused-value",
        ],
    )
    def test_a_page_in_another_shape_is_unreadable(self, fault: str) -> None:
        page = self._faulty_page(fault)

        findings = LessonPageFile().findings(page, "docs/lessons.md")

        assert FindingKind.LESSON_PAGE_UNREADABLE in [finding.kind for finding in findings]
        assert {finding.file for finding in findings} == {"docs/lessons.md"}
        with pytest.raises(SERuleLessonPageUnreadableError):
            LessonPageFile().parse(page)

    def test_reading_a_page_in_another_shape_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "lessons.md"
        path.write_bytes(self._faulty_page("stray-line").encode("utf-8"))

        with pytest.raises(SERuleLessonPageUnreadableError):
            LessonPageFile().read(path)

    def test_the_numbers_are_those_of_every_heading_even_of_a_broken_page(self) -> None:
        file = LessonPageFile()
        page = file.render([a_lesson(7), a_lesson(2), a_lesson(7)])

        assert file.numbers(page.replace("- **Cause:**", "Stray:")) == [2, 7, 7]
