from __future__ import annotations

from typing import List, Optional

from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.lesson import Lesson


def a_long_text(subject: str) -> str:
    return " ".join([f"The {subject} of the run-time lesson is told at length, well-known words included."] * 5)


def a_lesson(
    number: int = 1,
    status: LessonStatus = LessonStatus.OPEN,
    title: Optional[str] = None,
    seen: str = "While a ticket ran.",
    what: str = "A check was skipped.",
    cause: str = "No rule asked for it.",
    fix: str = "",
    tests: Optional[List[str]] = None,
    rules: Optional[List[str]] = None,
) -> Lesson:
    return Lesson(
        number=number,
        title=title if title else f"Problem number {number}",
        date="2026-12-29",
        status=status,
        seen=seen,
        what=what,
        cause=cause,
        fix=fix,
        tests=tests if tests else [],
        rules=rules if rules else [],
    )


def a_closed_lesson(number: int = 1) -> Lesson:
    return a_lesson(
        number,
        status=LessonStatus.CLOSED,
        fix="The check runs again.",
        tests=["tests/test_check.py"],
        rules=["RULE-1", "RULE-2"],
    )


def a_long_lesson(number: int = 1) -> Lesson:
    return a_lesson(
        number,
        status=LessonStatus.CLOSED,
        seen=a_long_text("sighting"),
        what=a_long_text("event"),
        cause=a_long_text("cause"),
        fix=a_long_text("fix"),
        tests=[f"tests/module/rule/lesson/test_case_number_{index}.py" for index in range(8)],
        rules=[f"RULE-{index}" for index in range(30)],
    )


def sample_lessons() -> List[Lesson]:
    return [
        a_lesson(1),
        a_lesson(2, status=LessonStatus.WORKED_AROUND, fix="Run it by hand."),
        a_long_lesson(3),
        a_lesson(12, status=LessonStatus.BY_DESIGN),
    ]


def without_line(page: str, start: str) -> str:
    lines = page.split("\n")
    kept = [line for line in lines if not line.startswith(start)]
    assert len(kept) == len(lines) - 1
    return "\n".join(kept)


def replaced(page: str, old: str, new: str) -> str:
    assert page.count(old) == 1
    return page.replace(old, new)
