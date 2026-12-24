from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.count.count import PartCount
from hscaffold.model.module.setup.interview.count.exception import (
    SEInvalidPartCountException,
    SEPartCountInvalidCount,
    SEPartCountInvalidPart,
    SEPartCountUnbalanced,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart


def a_count() -> Dict[str, JsonValue]:
    return {
        "part": "functional",
        "topics": 15,
        "answered": 1,
        "proposed": 2,
        "open": 3,
        "not-applicable": 4,
        "to-do": 5,
    }


class TestPartCount:
    def test_defaults(self) -> None:
        count = PartCount.model_validate(a_count())

        assert count.part == "functional"
        assert count.topics == 15
        assert count.answered == 1
        assert count.proposed == 2
        assert count.open == 3
        assert count.not_applicable == 4
        assert count.to_do == 5
        assert isinstance(count, InterviewModel)

    def test_full_valid_construction(self) -> None:
        count = PartCount(part="total", topics=0, answered=0, proposed=0, open=0, not_applicable=0, to_do=0)

        assert PartCount.TOTAL == "total"
        assert count.part == PartCount.TOTAL
        assert count.topics == 0

    @pytest.mark.parametrize("part", [*[part.value for part in InterviewPart], "total"])
    def test_every_interview_part_and_the_total_are_accepted(self, part: str) -> None:
        data = a_count()
        data["part"] = part

        assert PartCount.model_validate(data).part == part

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("part", SEPartCountInvalidPart),
            ("topics", SEPartCountInvalidCount),
            ("answered", SEPartCountInvalidCount),
            ("proposed", SEPartCountInvalidCount),
            ("open", SEPartCountInvalidCount),
            ("not-applicable", SEPartCountInvalidCount),
            ("to-do", SEPartCountInvalidCount),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_count()
        data[field] = None

        with pytest.raises(exception):
            PartCount.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("part", "", SEPartCountInvalidPart),
            ("part", "business", SEPartCountInvalidPart),
            ("part", 5, SEPartCountInvalidPart),
            ("topics", -1, SEPartCountInvalidCount),
            ("topics", True, SEPartCountInvalidCount),
            ("topics", "15", SEPartCountInvalidCount),
            ("answered", -1, SEPartCountInvalidCount),
            ("answered", True, SEPartCountInvalidCount),
            ("answered", 1.5, SEPartCountInvalidCount),
            ("proposed", -1, SEPartCountInvalidCount),
            ("proposed", True, SEPartCountInvalidCount),
            ("proposed", "2", SEPartCountInvalidCount),
            ("open", -1, SEPartCountInvalidCount),
            ("open", False, SEPartCountInvalidCount),
            ("open", "3", SEPartCountInvalidCount),
            ("not-applicable", -1, SEPartCountInvalidCount),
            ("not-applicable", True, SEPartCountInvalidCount),
            ("not-applicable", "4", SEPartCountInvalidCount),
            ("to-do", -1, SEPartCountInvalidCount),
            ("to-do", True, SEPartCountInvalidCount),
            ("to-do", "5", SEPartCountInvalidCount),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_count()
        data[field] = value

        with pytest.raises(exception):
            PartCount.model_validate(data)

    @pytest.mark.parametrize("field", ["topics", "answered", "proposed", "open", "not-applicable", "to-do"])
    def test_counts_that_do_not_add_up_to_the_topics_are_refused(self, field: str) -> None:
        data = a_count()
        data[field] = 20

        with pytest.raises(SEPartCountUnbalanced):
            PartCount.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEPartCountInvalidCount, SEPartCountInvalidPart, SEPartCountUnbalanced],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPartCountException)
        assert issubclass(SEInvalidPartCountException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_count()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PartCount.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        count = PartCount.model_validate(a_count())

        with pytest.raises(ValidationError):
            count.topics = 16

    def test_the_kebab_case_aliases_are_what_is_written(self) -> None:
        dumped = PartCount.model_validate(a_count()).model_dump(by_alias=True)

        assert dumped["not-applicable"] == 4
        assert dumped["to-do"] == 5
        assert "not_applicable" not in dumped
        assert "to_do" not in dumped

    def test_round_trip(self) -> None:
        count = PartCount.model_validate(a_count())

        assert PartCount.model_validate(count.model_dump()) == count
        assert PartCount.model_validate_json(count.model_dump_json()) == count
