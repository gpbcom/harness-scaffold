from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.contradiction.enums import ContradictionValueKind
from hscaffold.model.module.spec.contradiction.value.exception import (
    SEInvalidStatementValueException,
    SEStatementValueInvalidKind,
    SEStatementValueInvalidSpan,
    SEStatementValueInvalidUnit,
    SEStatementValueInvalidValue,
)
from hscaffold.model.module.spec.contradiction.value.value import StatementValue

VALID: Dict[str, JsonValue] = {"kind": "number", "unit": "second", "value": "30", "span": "30 seconds"}


def a_value(**changes: JsonValue) -> StatementValue:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return StatementValue.model_validate(data)


class TestStatementValue:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "unit"}
        assert StatementValue.model_validate(values).unit is None

    @pytest.mark.parametrize("field", ["kind", "value", "span"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            StatementValue.model_validate(values)

    def test_full_valid_construction(self) -> None:
        value = StatementValue(kind=ContradictionValueKind.LIMIT, unit="byte", value="at most", span=" at most 5 ")
        assert value.kind is ContradictionValueKind.LIMIT
        assert (value.unit, value.value, value.span) == ("byte", "at most", " at most 5 ")

    def test_none_becomes_the_default(self) -> None:
        assert a_value(unit=None).unit is None

    def test_a_kind_is_accepted_as_its_value(self) -> None:
        assert a_value(kind="modal").kind is ContradictionValueKind.MODAL

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SEStatementValueInvalidKind),
            ("kind", 3, SEStatementValueInvalidKind),
            ("unit", "", SEStatementValueInvalidUnit),
            ("unit", "   ", SEStatementValueInvalidUnit),
            ("unit", "Second", SEStatementValueInvalidUnit),
            ("unit", "two--words", SEStatementValueInvalidUnit),
            ("unit", "snake_case", SEStatementValueInvalidUnit),
            ("unit", 3, SEStatementValueInvalidUnit),
            ("value", "", SEStatementValueInvalidValue),
            ("value", "   ", SEStatementValueInvalidValue),
            ("value", "a\nb", SEStatementValueInvalidValue),
            ("value", 3, SEStatementValueInvalidValue),
            ("span", "", SEStatementValueInvalidSpan),
            ("span", "a\nb", SEStatementValueInvalidSpan),
            ("span", 3, SEStatementValueInvalidSpan),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_value(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_value(colour="red")

    def test_the_value_is_stripped_and_the_span_is_kept_as_found(self) -> None:
        value = a_value(value="  30  ", span="  30 seconds ")
        assert value.value == "30"
        assert value.span == "  30 seconds "

    def test_the_unit_is_stripped(self) -> None:
        assert a_value(unit=" second ").unit == "second"

    def test_the_key_is_the_kind_and_the_unit(self) -> None:
        assert a_value().key == ("number", "second")

    def test_the_key_of_a_value_without_unit_has_an_empty_unit(self) -> None:
        assert a_value(kind="modal", unit=None).key == ("modal", "")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_value().value = "40"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEStatementValueInvalidKind,
            SEStatementValueInvalidSpan,
            SEStatementValueInvalidUnit,
            SEStatementValueInvalidValue,
        ):
            assert issubclass(exception, SEInvalidStatementValueException)
        assert issubclass(SEInvalidStatementValueException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        value = a_value()
        assert StatementValue.model_validate(value.model_dump(by_alias=True)) == value
        assert StatementValue.model_validate_json(value.model_dump_json(by_alias=True)) == value
