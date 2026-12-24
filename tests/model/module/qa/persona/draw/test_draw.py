from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.model.module.qa.persona.draw.exception import (
    SEInvalidPersonaDrawException,
    SEPersonaDrawInvalidDenied,
    SEPersonaDrawInvalidPersonas,
    SEPersonaDrawInvalidRefusals,
)
from hscaffold.model.module.qa.persona.persona import QaPersona


def a_persona() -> QaPersona:
    return QaPersona.model_validate(
        {
            "id": "field-technician",
            "spec-name": "Field technician",
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "approved",
        }
    )


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "personas": [a_persona().model_dump(mode="json")],
        "refusals": ["The persona anna is refused."],
        "denied": ["../src/app.py"],
    }
    data.update(changes)
    return data


class TestPersonaDraw:
    def test_defaults(self) -> None:
        draw = PersonaDraw()

        assert draw.personas == []
        assert draw.refusals == []
        assert draw.denied == []

    def test_full_valid_construction(self) -> None:
        draw = PersonaDraw.model_validate(a_data(refusals=["  The persona anna is refused.  "]))

        assert draw.personas == [a_persona()]
        assert draw.refusals == ["The persona anna is refused."]
        assert draw.denied == ["../src/app.py"]

    def test_persona_instances_are_accepted(self) -> None:
        assert PersonaDraw(personas=[a_persona()]).personas == [a_persona()]

    def test_none_becomes_the_default(self) -> None:
        draw = PersonaDraw.model_validate({"personas": None, "refusals": None, "denied": None})

        assert draw == PersonaDraw()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("personas", "anna", SEPersonaDrawInvalidPersonas),
            ("personas", 5, SEPersonaDrawInvalidPersonas),
            ("personas", True, SEPersonaDrawInvalidPersonas),
            ("personas", ["anna"], SEPersonaDrawInvalidPersonas),
            ("personas", [5], SEPersonaDrawInvalidPersonas),
            ("refusals", "refused", SEPersonaDrawInvalidRefusals),
            ("refusals", 5, SEPersonaDrawInvalidRefusals),
            ("refusals", True, SEPersonaDrawInvalidRefusals),
            ("refusals", [""], SEPersonaDrawInvalidRefusals),
            ("refusals", ["   "], SEPersonaDrawInvalidRefusals),
            ("refusals", [5], SEPersonaDrawInvalidRefusals),
            ("refusals", [None], SEPersonaDrawInvalidRefusals),
            ("denied", "../src/app.py", SEPersonaDrawInvalidDenied),
            ("denied", 5, SEPersonaDrawInvalidDenied),
            ("denied", True, SEPersonaDrawInvalidDenied),
            ("denied", [""], SEPersonaDrawInvalidDenied),
            ("denied", ["   "], SEPersonaDrawInvalidDenied),
            ("denied", [5], SEPersonaDrawInvalidDenied),
            ("denied", [None], SEPersonaDrawInvalidDenied),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            PersonaDraw.model_validate(a_data(**{field: value}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PersonaDraw.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        draw = PersonaDraw()

        with pytest.raises(ValidationError):
            draw.denied = ["../src/app.py"]

    @pytest.mark.parametrize(
        "exception",
        [SEPersonaDrawInvalidDenied, SEPersonaDrawInvalidPersonas, SEPersonaDrawInvalidRefusals],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPersonaDrawException)
        assert issubclass(SEInvalidPersonaDrawException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        draw = PersonaDraw(personas=[a_persona()], refusals=["Refused."], denied=["../src/app.py"])

        assert PersonaDraw.model_validate(draw.model_dump()) == draw
        assert PersonaDraw.model_validate_json(draw.model_dump_json()) == draw
