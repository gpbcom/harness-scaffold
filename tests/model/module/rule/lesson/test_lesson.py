from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.exception import (
    SEInvalidLessonException,
    SELessonInvalidCause,
    SELessonInvalidDate,
    SELessonInvalidFix,
    SELessonInvalidNumber,
    SELessonInvalidRules,
    SELessonInvalidSeen,
    SELessonInvalidStatus,
    SELessonInvalidTests,
    SELessonInvalidTitle,
    SELessonInvalidWhat,
)
from hscaffold.model.module.rule.lesson.lesson import Lesson


class TestLesson:
    def test_defaults(self) -> None:
        lesson = Lesson(number=1, title="A title", date="2026-12-29", seen="Seen.", what="What.", cause="Cause.")

        assert lesson.status is LessonStatus.OPEN
        assert lesson.fix == ""
        assert lesson.tests == []
        assert lesson.rules == []

    def test_full_valid_construction(self) -> None:
        lesson = Lesson.model_validate(
            {
                "number": 12,
                "title": "  A title.  ",
                "date": "2028-02-29",
                "status": "worked-around",
                "seen": "  In a run.  ",
                "what": "  It failed.  ",
                "cause": "  No check.  ",
                "fix": "  Added a check.  ",
                "tests": ["  tests/test_a.py  ", "tests/test_b.py"],
                "rules": ["  TKT-1  "],
            }
        )

        assert lesson.number == 12
        assert lesson.title == "A title."
        assert lesson.date == "2028-02-29"
        assert lesson.status is LessonStatus.WORKED_AROUND
        assert lesson.seen == "In a run."
        assert lesson.what == "It failed."
        assert lesson.cause == "No check."
        assert lesson.fix == "Added a check."
        assert lesson.tests == ["tests/test_a.py", "tests/test_b.py"]
        assert lesson.rules == ["TKT-1"]

    def test_none_becomes_the_default(self) -> None:
        lesson = Lesson.model_validate(
            {
                "number": 1,
                "title": "A title",
                "date": "2026-12-29",
                "status": None,
                "seen": "Seen.",
                "what": "What.",
                "cause": "Cause.",
                "fix": None,
                "tests": None,
                "rules": None,
            }
        )

        assert lesson.status is LessonStatus.OPEN
        assert lesson.fix == ""
        assert lesson.tests == []
        assert lesson.rules == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", 0, SELessonInvalidNumber),
            ("number", -1, SELessonInvalidNumber),
            ("number", True, SELessonInvalidNumber),
            ("number", False, SELessonInvalidNumber),
            ("number", 1.5, SELessonInvalidNumber),
            ("number", "1", SELessonInvalidNumber),
            ("number", None, SELessonInvalidNumber),
            ("title", "", SELessonInvalidTitle),
            ("title", "   ", SELessonInvalidTitle),
            ("title", "Two\nlines", SELessonInvalidTitle),
            ("title", "Two\rlines", SELessonInvalidTitle),
            ("title", "One | two", SELessonInvalidTitle),
            ("title", 5, SELessonInvalidTitle),
            ("title", None, SELessonInvalidTitle),
            ("date", "2026-02-30", SELessonInvalidDate),
            ("date", "2026-02-29", SELessonInvalidDate),
            ("date", "2026-13-01", SELessonInvalidDate),
            ("date", "2026-1-1", SELessonInvalidDate),
            ("date", "20260101", SELessonInvalidDate),
            ("date", "01/01/2026", SELessonInvalidDate),
            ("date", "", SELessonInvalidDate),
            ("date", 20260101, SELessonInvalidDate),
            ("date", None, SELessonInvalidDate),
            ("status", "done", SELessonInvalidStatus),
            ("status", "OPEN", SELessonInvalidStatus),
            ("status", True, SELessonInvalidStatus),
            ("status", 1, SELessonInvalidStatus),
            ("seen", "", SELessonInvalidSeen),
            ("seen", "   ", SELessonInvalidSeen),
            ("seen", 5, SELessonInvalidSeen),
            ("seen", None, SELessonInvalidSeen),
            ("what", "", SELessonInvalidWhat),
            ("what", "   ", SELessonInvalidWhat),
            ("what", 5, SELessonInvalidWhat),
            ("what", None, SELessonInvalidWhat),
            ("cause", "", SELessonInvalidCause),
            ("cause", "   ", SELessonInvalidCause),
            ("cause", 5, SELessonInvalidCause),
            ("cause", None, SELessonInvalidCause),
            ("fix", 5, SELessonInvalidFix),
            ("fix", True, SELessonInvalidFix),
            ("fix", ["a"], SELessonInvalidFix),
            ("tests", "tests/test_a.py", SELessonInvalidTests),
            ("tests", 5, SELessonInvalidTests),
            ("tests", [""], SELessonInvalidTests),
            ("tests", ["   "], SELessonInvalidTests),
            ("tests", ["a`b"], SELessonInvalidTests),
            ("tests", [5], SELessonInvalidTests),
            ("tests", [None], SELessonInvalidTests),
            ("rules", "TKT-1", SELessonInvalidRules),
            ("rules", 5, SELessonInvalidRules),
            ("rules", [""], SELessonInvalidRules),
            ("rules", ["   "], SELessonInvalidRules),
            ("rules", ["`TKT-1`"], SELessonInvalidRules),
            ("rules", [5], SELessonInvalidRules),
            ("rules", [None], SELessonInvalidRules),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {
            "number": 1,
            "title": "A title",
            "date": "2026-12-29",
            "seen": "Seen.",
            "what": "What.",
            "cause": "Cause.",
        }
        data[field] = value

        with pytest.raises(exception):
            Lesson.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Lesson.model_validate(
                {
                    "number": 1,
                    "title": "A title",
                    "date": "2026-12-29",
                    "seen": "Seen.",
                    "what": "What.",
                    "cause": "Cause.",
                    "colour": "red",
                }
            )

    def test_round_trip(self) -> None:
        lesson = Lesson(
            number=3,
            title="A title",
            date="2026-12-29",
            status=LessonStatus.CLOSED,
            seen="Seen.",
            what="What.",
            cause="Cause.",
            fix="Fix.",
            tests=["tests/test_a.py"],
            rules=["TKT-22"],
        )

        assert Lesson.model_validate(lesson.model_dump()) == lesson
        assert Lesson.model_validate_json(lesson.model_dump_json()) == lesson

    @pytest.mark.parametrize(("number", "ident"), [(1, "L-01"), (12, "L-12"), (123, "L-123")])
    def test_the_ident_writes_the_number_with_two_digits_at_least(self, number: int, ident: str) -> None:
        lesson = Lesson(number=number, title="A", date="2026-12-29", seen="S.", what="W.", cause="C.")

        assert lesson.ident == ident

    def test_a_missing_required_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            Lesson.model_validate({"number": 1, "title": "A", "date": "2026-12-29", "seen": "S.", "what": "W."})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        lesson = Lesson(number=1, title="A", date="2026-12-29", seen="S.", what="W.", cause="C.")

        with pytest.raises(ValidationError):
            lesson.title = "B"

    @pytest.mark.parametrize(
        "exception",
        [
            SELessonInvalidCause,
            SELessonInvalidDate,
            SELessonInvalidFix,
            SELessonInvalidNumber,
            SELessonInvalidRules,
            SELessonInvalidSeen,
            SELessonInvalidStatus,
            SELessonInvalidTests,
            SELessonInvalidTitle,
            SELessonInvalidWhat,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidLessonException)
        assert issubclass(SEInvalidLessonException, SEInvalidModelException)
