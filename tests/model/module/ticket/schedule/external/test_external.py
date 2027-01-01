from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.external.exception import (
    SEExternalGroupInvalidItems,
    SEExternalGroupInvalidKey,
    SEInvalidExternalGroupException,
)
from hscaffold.model.module.ticket.schedule.external.external import ExternalGroup


class TestExternalGroup:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"key": "pilot", "items": [["T0.01", "A pilot signs."]]}

    def test_defaults(self) -> None:
        assert ExternalGroup.model_validate({"key": "pilot"}).items == []
        assert ExternalGroup.model_fields["key"].is_required()

    def test_full_valid_construction(self) -> None:
        group = ExternalGroup(key=" pilot ", items=[["T0.02", "B."], ["T0.01", "A."]])

        assert group.key == " pilot "
        assert group.items == [["T0.02", "B."], ["T0.01", "A."]]

    def test_none_becomes_the_default(self) -> None:
        assert ExternalGroup.model_validate({**self._data(), "items": None}).items == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEExternalGroupInvalidKey),
            ("key", 5, SEExternalGroupInvalidKey),
            ("key", None, SEExternalGroupInvalidKey),
            ("items", "x", SEExternalGroupInvalidItems),
            ("items", ["x"], SEExternalGroupInvalidItems),
            ("items", [[5]], SEExternalGroupInvalidItems),
            ("items", [[""]], SEExternalGroupInvalidItems),
            ("items", {"T0.01": "A."}, SEExternalGroupInvalidItems),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ExternalGroup.model_validate({**self._data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ExternalGroup.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        group = ExternalGroup.model_validate(self._data())

        assert group.model_dump() == {"key": "pilot", "items": [["T0.01", "A pilot signs."]]}
        assert ExternalGroup.model_validate(group.model_dump()) == group
        assert ExternalGroup.model_validate_json(group.model_dump_json()) == group

    def test_the_model_is_frozen(self) -> None:
        group = ExternalGroup.model_validate(self._data())

        with pytest.raises(ValidationError):
            group.key = "other"

    @pytest.mark.parametrize("exception", [SEExternalGroupInvalidItems, SEExternalGroupInvalidKey])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidExternalGroupException)
        assert issubclass(SEInvalidExternalGroupException, SEInvalidModelException)
