from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.exception import (
    SEInvalidTextEntryException,
    SETextEntryInvalidKey,
    SETextEntryInvalidValue,
)
from hscaffold.model.core.entry.text.text import TextEntry

VALID: Dict[str, str] = {"key": "name", "value": "harness"}


class TestTextEntry:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as raised:
            TextEntry.model_validate({})
        assert sorted(error["loc"][0] for error in raised.value.errors()) == ["key", "value"]

    def test_full_valid_construction(self) -> None:
        entry = TextEntry(key="name", value="harness")
        assert (entry.key, entry.value) == ("name", "harness")

    @pytest.mark.parametrize(
        ("field", "exception"), [("key", SETextEntryInvalidKey), ("value", SETextEntryInvalidValue)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            TextEntry.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SETextEntryInvalidKey),
            ("key", 1, SETextEntryInvalidKey),
            ("key", True, SETextEntryInvalidKey),
            ("key", ["name"], SETextEntryInvalidKey),
            ("value", 1, SETextEntryInvalidValue),
            ("value", 1.5, SETextEntryInvalidValue),
            ("value", False, SETextEntryInvalidValue),
            ("value", ["harness"], SETextEntryInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            TextEntry.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidTextEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TextEntry.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = TextEntry.model_validate(VALID)
        assert entry.model_dump() == VALID
        assert TextEntry.model_validate(entry.model_dump()) == entry
        assert TextEntry.model_validate_json(entry.model_dump_json()) == entry

    @pytest.mark.parametrize("value", ["", " spaced ", "two\nlines"])
    def test_a_value_is_kept_as_given(self, value: str) -> None:
        assert TextEntry(key="name", value=value).value == value

    def test_a_key_is_never_stripped(self) -> None:
        assert TextEntry(key=" name ", value="a").key == " name "

    def test_the_model_is_frozen(self) -> None:
        entry = TextEntry.model_validate(VALID)
        with pytest.raises(ValidationError):
            entry.value = "other"
