from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.kind.exception import (
    SEAreaKindInvalidKind,
    SEAreaKindInvalidLabel,
    SEAreaKindInvalidPattern,
    SEInvalidAreaKindException,
)
from hscaffold.model.module.ticket.schedule.kind.kind import AreaKind


def valid_data() -> Dict[str, JsonValue]:
    return {"kind": "front-end", "label": "front end", "pattern": "^frontend/"}


class TestAreaKind:
    def test_defaults(self) -> None:
        for name in ("kind", "label", "pattern"):
            assert AreaKind.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        area = AreaKind(kind=" sdk2 ", label=" SDK ", pattern="^sdk$")

        assert area.kind == "sdk2"
        assert area.label == "SDK"
        assert area.pattern == "^sdk$"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("kind", SEAreaKindInvalidKind), ("label", SEAreaKindInvalidLabel), ("pattern", SEAreaKindInvalidPattern)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            AreaKind.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "", SEAreaKindInvalidKind),
            ("kind", "Front-end", SEAreaKindInvalidKind),
            ("kind", "front_end", SEAreaKindInvalidKind),
            ("kind", "front end", SEAreaKindInvalidKind),
            ("kind", "-front", SEAreaKindInvalidKind),
            ("kind", "2d", SEAreaKindInvalidKind),
            ("kind", 5, SEAreaKindInvalidKind),
            ("label", "", SEAreaKindInvalidLabel),
            ("label", "  ", SEAreaKindInvalidLabel),
            ("label", 5, SEAreaKindInvalidLabel),
            ("pattern", "", SEAreaKindInvalidPattern),
            ("pattern", "(", SEAreaKindInvalidPattern),
            ("pattern", "[a-", SEAreaKindInvalidPattern),
            ("pattern", 5, SEAreaKindInvalidPattern),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            AreaKind.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AreaKind.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        area = AreaKind.model_validate(valid_data())

        assert AreaKind.model_validate(area.model_dump()) == area
        assert AreaKind.model_validate_json(area.model_dump_json()) == area

    def test_the_model_is_frozen(self) -> None:
        area = AreaKind.model_validate(valid_data())

        with pytest.raises(ValidationError):
            area.label = "Other"

    @pytest.mark.parametrize("exception", [SEAreaKindInvalidKind, SEAreaKindInvalidLabel, SEAreaKindInvalidPattern])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAreaKindException)
        assert issubclass(SEInvalidAreaKindException, SEInvalidModelException)
