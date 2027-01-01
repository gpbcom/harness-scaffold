from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException, SEJsonEntryInvalidKey
from hscaffold.model.core.entry.value.value import JsonEntry

VALID: Dict[str, JsonValue] = {"key": "settings", "value": {"depth": 2, "tools": ["ruff"]}}


class TestJsonEntry:
    def test_defaults(self) -> None:
        assert JsonEntry(key="settings").value is None

    def test_full_valid_construction(self) -> None:
        entry = JsonEntry(key="settings", value={"depth": 2, "tools": ["ruff"]})
        assert (entry.key, entry.value) == ("settings", {"depth": 2, "tools": ["ruff"]})

    def test_none_becomes_the_default(self) -> None:
        assert JsonEntry.model_validate({"key": "settings", "value": None}) == JsonEntry(key="settings")
        with pytest.raises(SEJsonEntryInvalidKey):
            JsonEntry.model_validate({**VALID, "key": None})

    @pytest.mark.parametrize("value", ["", 1, True, ["settings"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEJsonEntryInvalidKey) as raised:
            JsonEntry.model_validate({**VALID, "key": value})
        assert isinstance(raised.value, SEInvalidJsonEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            JsonEntry.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = JsonEntry.model_validate(VALID)
        assert entry.model_dump() == VALID
        assert JsonEntry.model_validate(entry.model_dump()) == entry
        assert JsonEntry.model_validate_json(entry.model_dump_json()) == entry

    @pytest.mark.parametrize(
        "value",
        ["", " spaced ", 0, 3, 1.5, True, False, [], [1, "two", None], {}, {"nested": {"list": [False]}}],
    )
    def test_a_json_value_is_kept_as_given(self, value: JsonValue) -> None:
        kept = JsonEntry(key="settings", value=value).value
        assert kept == value
        assert type(kept) is type(value)

    def test_a_key_is_never_stripped(self) -> None:
        assert JsonEntry(key=" settings ").key == " settings "

    def test_the_model_is_frozen(self) -> None:
        entry = JsonEntry.model_validate(VALID)
        with pytest.raises(ValidationError):
            entry.value = None
