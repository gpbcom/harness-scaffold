from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.lesson.enums import LessonStatus


class TestEnums:
    def test_the_lesson_statuses_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "BY_DESIGN": "by-design",
            "CLOSED": "closed",
            "OPEN": "open",
            "WORKED_AROUND": "worked-around",
        }

        assert {status.name: status.value for status in LessonStatus} == expected

    def test_a_lesson_status_is_built_from_its_value(self) -> None:
        assert LessonStatus("worked-around") is LessonStatus.WORKED_AROUND

    def test_an_unknown_lesson_status_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid LessonStatus"):
            LessonStatus("by_design")
