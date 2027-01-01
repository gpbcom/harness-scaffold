from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.listing.exception import (
    SEInvalidListEntryException,
    SEListEntryInvalidKey,
    SEListEntryInvalidValues,
)
from hscaffold.model.core.entry.listing.listing import ListEntry

VALID: Dict[str, JsonValue] = {"key": "tools", "values": ["ruff", "mypy"]}


class TestListEntry:
    def test_defaults(self) -> None:
        assert ListEntry(key="tools").values == []

    def test_full_valid_construction(self) -> None:
        entry = ListEntry(key="tools", values=["ruff", "mypy"])
        assert (entry.key, entry.values) == ("tools", ["ruff", "mypy"])

    def test_none_becomes_the_default(self) -> None:
        assert ListEntry.model_validate({"key": "tools", "values": None}) == ListEntry(key="tools")
        with pytest.raises(SEListEntryInvalidKey):
            ListEntry.model_validate({**VALID, "key": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEListEntryInvalidKey),
            ("key", 1, SEListEntryInvalidKey),
            ("key", True, SEListEntryInvalidKey),
            ("values", "ruff", SEListEntryInvalidValues),
            ("values", 1, SEListEntryInvalidValues),
            ("values", {"ruff": "mypy"}, SEListEntryInvalidValues),
            ("values", ["ruff", 1], SEListEntryInvalidValues),
            ("values", [None], SEListEntryInvalidValues),
            ("values", [["ruff"]], SEListEntryInvalidValues),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            ListEntry.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidListEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ListEntry.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = ListEntry.model_validate(VALID)
        assert entry.model_dump() == VALID
        assert ListEntry.model_validate(entry.model_dump()) == entry
        assert ListEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_a_tuple_is_read_in_its_order(self) -> None:
        assert ListEntry.model_validate({"key": "tools", "values": ("mypy", "ruff")}).values == ["mypy", "ruff"]

    def test_the_model_is_frozen(self) -> None:
        entry = ListEntry.model_validate(VALID)
        with pytest.raises(ValidationError):
            entry.values = []
