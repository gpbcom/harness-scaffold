from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.data.model.field.exception import (
    SEDataFieldInvalidName,
    SEDataFieldInvalidRequired,
    SEDataFieldInvalidRule,
    SEDataFieldInvalidType,
    SEInvalidDataFieldException,
)
from hscaffold.model.module.spec.data.model.field.field import DataField


class TestDataField:
    def test_defaults(self) -> None:
        field = DataField(name="total", type="decimal")

        assert field.name == "total"
        assert field.type == "decimal"
        assert field.required is True
        assert field.rule is None

    def test_full_valid_construction(self) -> None:
        field = DataField.model_validate(
            {"name": "  total  ", "type": " decimal ", "required": False, "rule": " at least zero "}
        )

        assert field.name == "total"
        assert field.type == "decimal"
        assert field.required is False
        assert field.rule == "at least zero"

    def test_none_becomes_the_default(self) -> None:
        field = DataField.model_validate({"name": "total", "type": "decimal", "required": None, "rule": None})

        assert field.required is True
        assert field.rule is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEDataFieldInvalidName),
            ("name", "   ", SEDataFieldInvalidName),
            ("name", 5, SEDataFieldInvalidName),
            ("name", True, SEDataFieldInvalidName),
            ("name", None, SEDataFieldInvalidName),
            ("type", "", SEDataFieldInvalidType),
            ("type", "  ", SEDataFieldInvalidType),
            ("type", 5, SEDataFieldInvalidType),
            ("type", None, SEDataFieldInvalidType),
            ("required", "yes", SEDataFieldInvalidRequired),
            ("required", 1, SEDataFieldInvalidRequired),
            ("required", 0, SEDataFieldInvalidRequired),
            ("rule", "", SEDataFieldInvalidRule),
            ("rule", "  ", SEDataFieldInvalidRule),
            ("rule", 5, SEDataFieldInvalidRule),
            ("rule", True, SEDataFieldInvalidRule),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "total", "type": "decimal"}
        data[field] = value

        with pytest.raises(exception):
            DataField.model_validate(data)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        for exception in (
            SEDataFieldInvalidName,
            SEDataFieldInvalidRequired,
            SEDataFieldInvalidRule,
            SEDataFieldInvalidType,
        ):
            assert issubclass(exception, SEInvalidDataFieldException)
        assert issubclass(SEInvalidDataFieldException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DataField.model_validate({"name": "total", "type": "decimal", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        field = DataField(name="total", type="decimal")

        with pytest.raises(ValidationError):
            field.name = "other"

    def test_round_trip(self) -> None:
        field = DataField(name="total", type="decimal", required=False, rule="at least zero")

        assert DataField.model_validate(field.model_dump(by_alias=True)) == field
        assert DataField.model_validate_json(field.model_dump_json(by_alias=True)) == field
