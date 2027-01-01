from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import (
    SECountEntryInvalidCount,
    SECountEntryInvalidKey,
    SEInvalidCountEntryException,
)

VALID: Dict[str, JsonValue] = {"key": "tests", "count": 3}


class TestCountEntry:
    def test_defaults(self) -> None:
        assert CountEntry.COUNT_MIN == 0
        with pytest.raises(ValidationError) as raised:
            CountEntry.model_validate({})
        assert sorted(error["loc"][0] for error in raised.value.errors()) == ["count", "key"]

    def test_full_valid_construction(self) -> None:
        entry = CountEntry(key="tests", count=3)
        assert (entry.key, entry.count) == ("tests", 3)

    @pytest.mark.parametrize(
        ("field", "exception"), [("key", SECountEntryInvalidKey), ("count", SECountEntryInvalidCount)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            CountEntry.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SECountEntryInvalidKey),
            ("key", 1, SECountEntryInvalidKey),
            ("key", True, SECountEntryInvalidKey),
            ("count", -1, SECountEntryInvalidCount),
            ("count", True, SECountEntryInvalidCount),
            ("count", False, SECountEntryInvalidCount),
            ("count", 1.5, SECountEntryInvalidCount),
            ("count", "3", SECountEntryInvalidCount),
            ("count", [3], SECountEntryInvalidCount),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            CountEntry.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidCountEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CountEntry.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = CountEntry.model_validate(VALID)
        assert entry.model_dump() == VALID
        assert CountEntry.model_validate(entry.model_dump()) == entry
        assert CountEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_the_lowest_count_is_accepted(self) -> None:
        assert CountEntry(key="tests", count=CountEntry.COUNT_MIN).count == 0

    def test_a_key_is_never_stripped(self) -> None:
        assert CountEntry(key=" tests ", count=1).key == " tests "

    def test_the_model_is_frozen(self) -> None:
        entry = CountEntry.model_validate(VALID)
        with pytest.raises(ValidationError):
            entry.count = 4
