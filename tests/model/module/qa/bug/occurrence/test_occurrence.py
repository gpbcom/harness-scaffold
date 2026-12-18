from __future__ import annotations

# Standard library imports
from datetime import date, datetime
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.occurrence.exception import (
    SEBugOccurrenceInvalidBuild,
    SEBugOccurrenceInvalidDate,
    SEBugOccurrenceInvalidRun,
    SEInvalidBugOccurrenceException,
)
from hscaffold.model.module.qa.bug.occurrence.occurrence import BugOccurrence


def an_occurrence(**changes: JsonValue) -> BugOccurrence:
    data: Dict[str, JsonValue] = {"run": "run-0042", "build": "build-7", "date": "2026-12-18"}
    data.update(changes)
    return BugOccurrence.model_validate(data)


class TestBugOccurrence:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            BugOccurrence.model_validate({})

    @pytest.mark.parametrize("field", ["run", "build", "date"])
    def test_no_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"run": "run-0042", "build": "build-7", "date": "2026-12-18"}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            BugOccurrence.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        occurrence = BugOccurrence(run="run-0042", build="build-7", date=date(2026, 12, 18))
        assert (occurrence.run, occurrence.build, occurrence.date) == ("run-0042", "build-7", date(2026, 12, 18))

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("run", SEBugOccurrenceInvalidRun),
            ("build", SEBugOccurrenceInvalidBuild),
            ("date", SEBugOccurrenceInvalidDate),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_occurrence(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("run", "", SEBugOccurrenceInvalidRun),
            ("run", "   ", SEBugOccurrenceInvalidRun),
            ("run", "two words", SEBugOccurrenceInvalidRun),
            ("run", 3, SEBugOccurrenceInvalidRun),
            ("build", "", SEBugOccurrenceInvalidBuild),
            ("build", "two words", SEBugOccurrenceInvalidBuild),
            ("build", 3, SEBugOccurrenceInvalidBuild),
            ("date", "", SEBugOccurrenceInvalidDate),
            ("date", "18/12/2026", SEBugOccurrenceInvalidDate),
            ("date", "2026-13-40", SEBugOccurrenceInvalidDate),
            ("date", "2026-12-18T10:00:00", SEBugOccurrenceInvalidDate),
            ("date", 20261218, SEBugOccurrenceInvalidDate),
            ("date", True, SEBugOccurrenceInvalidDate),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_occurrence(**{field: bad})

    def test_a_datetime_is_refused_as_a_date(self) -> None:
        with pytest.raises(SEBugOccurrenceInvalidDate):
            BugOccurrence(run="run-0042", build="build-7", date=datetime(2026, 12, 18, 10, 0))

    def test_an_iso_string_becomes_a_date(self) -> None:
        assert an_occurrence(date="2026-12-18").date == date(2026, 12, 18)

    def test_the_message_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEBugOccurrenceInvalidDate, match="date"):
            an_occurrence(date="never")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_occurrence(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_occurrence().run = "run-0043"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun):
            assert issubclass(exception, SEInvalidBugOccurrenceException)
        assert issubclass(SEInvalidBugOccurrenceException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        occurrence = an_occurrence()
        assert BugOccurrence.model_validate(occurrence.model_dump(by_alias=True)) == occurrence
        assert BugOccurrence.model_validate_json(occurrence.model_dump_json(by_alias=True)) == occurrence
