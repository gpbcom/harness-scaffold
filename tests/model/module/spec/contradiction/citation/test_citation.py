from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.contradiction.citation.citation import LineCitation
from hscaffold.model.module.spec.contradiction.citation.exception import (
    SEInvalidLineCitationException,
    SELineCitationInvalidLine,
    SELineCitationInvalidSpecIds,
)


def valid_data() -> Dict[str, JsonValue]:
    return {"line": 3, "spec_ids": ["BR-F4-01", "UC-F4-01"]}


class TestLineCitation:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LineCitation.model_validate({})
        for name in ("line", "spec_ids"):
            assert LineCitation.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        item = LineCitation(line=1, spec_ids=[" BR-F4-01 ", "UC-F4-01"])

        assert item.line == 1
        assert item.spec_ids == ["BR-F4-01", "UC-F4-01"]

    @pytest.mark.parametrize(
        ("field", "exception"), [("line", SELineCitationInvalidLine), ("spec_ids", SELineCitationInvalidSpecIds)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            LineCitation.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("line", 0, SELineCitationInvalidLine),
            ("line", -1, SELineCitationInvalidLine),
            ("line", True, SELineCitationInvalidLine),
            ("line", "3", SELineCitationInvalidLine),
            ("line", 1.5, SELineCitationInvalidLine),
            ("spec_ids", [], SELineCitationInvalidSpecIds),
            ("spec_ids", "UC-F4-01", SELineCitationInvalidSpecIds),
            ("spec_ids", [""], SELineCitationInvalidSpecIds),
            ("spec_ids", ["  "], SELineCitationInvalidSpecIds),
            ("spec_ids", [5], SELineCitationInvalidSpecIds),
            ("spec_ids", ["UC-F4-01", "BR-F4-01"], SELineCitationInvalidSpecIds),
            ("spec_ids", ["UC-F4-01", "UC-F4-01"], SELineCitationInvalidSpecIds),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            LineCitation.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LineCitation.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        item = LineCitation.model_validate(valid_data())

        assert LineCitation.model_validate(item.model_dump()) == item
        assert LineCitation.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = LineCitation.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.line = 4

    @pytest.mark.parametrize("exception", [SELineCitationInvalidLine, SELineCitationInvalidSpecIds])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidLineCitationException)
        assert issubclass(SEInvalidLineCitationException, SEInvalidModelException)
