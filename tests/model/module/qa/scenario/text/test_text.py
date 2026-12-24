from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.scenario.text.exception import (
    SEInvalidSpecTextException,
    SESpecTextInvalidSpecId,
    SESpecTextInvalidText,
)
from hscaffold.model.module.qa.scenario.text.text import SpecText


def valid_data() -> Dict[str, JsonValue]:
    return {"spec_id": "UC-F1-04", "text": "# Close an order\nThe order is closed."}


class TestSpecText:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            SpecText.model_validate({})
        for name in ("spec_id", "text"):
            assert SpecText.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        item = SpecText(spec_id=" UC-F1-04 ", text=" # T\nBody. ")

        assert (item.spec_id, item.text) == ("UC-F1-04", "# T\nBody.")

    @pytest.mark.parametrize(
        ("field", "exception"), [("spec_id", SESpecTextInvalidSpecId), ("text", SESpecTextInvalidText)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            SpecText.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("spec_id", "", SESpecTextInvalidSpecId),
            ("spec_id", "  ", SESpecTextInvalidSpecId),
            ("spec_id", 5, SESpecTextInvalidSpecId),
            ("spec_id", True, SESpecTextInvalidSpecId),
            ("text", "", SESpecTextInvalidText),
            ("text", "  ", SESpecTextInvalidText),
            ("text", 5, SESpecTextInvalidText),
            ("text", ["a"], SESpecTextInvalidText),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            SpecText.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SpecText.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        item = SpecText.model_validate(valid_data())

        assert SpecText.model_validate(item.model_dump()) == item
        assert SpecText.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = SpecText.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.text = "Other."

    @pytest.mark.parametrize("exception", [SESpecTextInvalidSpecId, SESpecTextInvalidText])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSpecTextException)
        assert issubclass(SEInvalidSpecTextException, SEInvalidModelException)
