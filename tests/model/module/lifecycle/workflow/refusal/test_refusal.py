from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from hscaffold.model.module.lifecycle.workflow.refusal.exception import (
    SEInvalidPackRefusalException,
    SEPackRefusalInvalidDetail,
    SEPackRefusalInvalidKind,
    SEPackRefusalInvalidName,
    SEPackRefusalInvalidReason,
)
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal

Values = Dict[str, Union[str, int, PackKind, PackRefusalReason, None]]


class TestPackRefusal:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "kind": "rule",
            "name": "strict-typing",
            "reason": "engine-range",
            "detail": "The pack needs an engine >=0.6.",
        }

    def test_defaults(self) -> None:
        required = {name for name, field in PackRefusal.model_fields.items() if field.is_required()}
        assert required == {"kind", "name", "reason", "detail"}

    @pytest.mark.parametrize("missing", ["kind", "name", "reason", "detail"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackRefusal.model_validate(values)

    def test_full_valid_construction(self, values: Values) -> None:
        values["name"] = " strict-typing "
        values["detail"] = "  The pack needs an engine >=0.6.  "
        refusal = PackRefusal.model_validate(values)
        assert refusal.kind is PackKind.RULE
        assert refusal.name == "strict-typing"
        assert refusal.reason is PackRefusalReason.ENGINE_RANGE
        assert refusal.detail == "The pack needs an engine >=0.6."

    def test_enum_members_are_kept(self, values: Values) -> None:
        values["kind"] = PackKind.WORKFLOW
        values["reason"] = PackRefusalReason.UNSIGNED
        refusal = PackRefusal.model_validate(values)
        assert refusal.kind is PackKind.WORKFLOW
        assert refusal.reason is PackRefusalReason.UNSIGNED

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEPackRefusalInvalidKind),
            ("name", SEPackRefusalInvalidName),
            ("reason", SEPackRefusalInvalidReason),
            ("detail", SEPackRefusalInvalidDetail),
        ],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidPackRefusalException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            PackRefusal.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown", SEPackRefusalInvalidKind),
            ("kind", "", SEPackRefusalInvalidKind),
            ("kind", 3, SEPackRefusalInvalidKind),
            ("name", "", SEPackRefusalInvalidName),
            ("name", "Upper", SEPackRefusalInvalidName),
            ("name", "snake_case", SEPackRefusalInvalidName),
            ("name", "-lead", SEPackRefusalInvalidName),
            ("name", "two--dashes", SEPackRefusalInvalidName),
            ("name", 7, SEPackRefusalInvalidName),
            ("reason", "", SEPackRefusalInvalidReason),
            ("reason", "engine_range", SEPackRefusalInvalidReason),
            ("reason", "unknown", SEPackRefusalInvalidReason),
            ("reason", 3, SEPackRefusalInvalidReason),
            ("detail", "", SEPackRefusalInvalidDetail),
            ("detail", "   ", SEPackRefusalInvalidDetail),
            ("detail", 7, SEPackRefusalInvalidDetail),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int],
        exception: Type[SEInvalidPackRefusalException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception) as caught:
            PackRefusal.model_validate(values)
        assert caught.value.cause == f"Invalid {field}: {value!r}."
        assert caught.value.action.startswith("Must be")

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackRefusal.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        refusal = PackRefusal.model_validate(values)
        assert PackRefusal.model_validate(refusal.model_dump()) == refusal

    def test_the_model_is_frozen(self, values: Values) -> None:
        refusal = PackRefusal.model_validate(values)
        with pytest.raises(ValidationError):
            refusal.name = "other"

    def test_a_name_follows_the_pattern_of_a_pack_pin(self) -> None:
        assert PackRefusal.NAME_PATTERN == PackPin.NAME_PATTERN

    @pytest.mark.parametrize(
        "exception",
        [
            SEPackRefusalInvalidDetail,
            SEPackRefusalInvalidKind,
            SEPackRefusalInvalidName,
            SEPackRefusalInvalidReason,
        ],
    )
    def test_every_field_exception_belongs_to_the_invalid_model_family(
        self, exception: Type[SEInvalidPackRefusalException]
    ) -> None:
        assert issubclass(exception, SEInvalidPackRefusalException)
        assert issubclass(exception, SEInvalidModelException)
