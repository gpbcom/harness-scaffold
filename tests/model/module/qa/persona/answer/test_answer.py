from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.qa.persona.answer.answer import PersonaAnswer
from hscaffold.model.module.qa.persona.answer.exception import (
    SEInvalidPersonaAnswerException,
    SEPersonaAnswerInvalidDenied,
    SEPersonaAnswerInvalidPersonas,
)
from hscaffold.model.module.qa.persona.answer.record.record import PersonaRecord


class TestPersonaAnswer:
    def test_defaults(self) -> None:
        required = {name for name, field in PersonaAnswer.model_fields.items() if field.is_required()}
        assert required == {"personas"}
        assert PersonaAnswer.model_validate({"personas": []}).denied == []
        with pytest.raises(ValidationError):
            PersonaAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        records: List[Dict[str, JsonValue]] = [
            {"id": "ada", "spec-name": "Ada"},
            {"id": "grace", "habits": ["patient"]},
        ]
        answer = PersonaAnswer.model_validate(
            {"personas": tuple(records), "denied": (" /etc/shadow ", "", "   ", "secret/key.pem")}
        )
        assert answer.personas == [PersonaRecord.model_validate(record) for record in records]
        assert answer.denied == ["/etc/shadow", "secret/key.pem"]

    def test_none_becomes_the_default(self) -> None:
        answer = PersonaAnswer.model_validate({"personas": [{"id": "ada"}], "denied": None})
        assert answer.denied == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("personas", None, SEPersonaAnswerInvalidPersonas),
            ("personas", True, SEPersonaAnswerInvalidPersonas),
            ("personas", "Ada", SEPersonaAnswerInvalidPersonas),
            ("personas", {"name": "Ada"}, SEPersonaAnswerInvalidPersonas),
            ("personas", [{"name": "Ada"}, "Grace"], SEPersonaAnswerInvalidPersonas),
            ("denied", True, SEPersonaAnswerInvalidDenied),
            ("denied", "/etc/shadow", SEPersonaAnswerInvalidDenied),
            ("denied", {"path": "/etc/shadow"}, SEPersonaAnswerInvalidDenied),
            ("denied", ["/etc/shadow", 3], SEPersonaAnswerInvalidDenied),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidPersonaAnswerException]
    ) -> None:
        values: Dict[str, JsonValue] = {"personas": [{"name": "Ada"}], field: value}
        with pytest.raises(exception):
            PersonaAnswer.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PersonaAnswer.model_validate({"personas": [], "token": "secret"})

    def test_round_trip(self) -> None:
        answer = PersonaAnswer.model_validate({"personas": [{"spec-name": "Ada"}], "denied": ["secret/key.pem"]})
        dumped = answer.model_dump(mode="json")
        assert dumped == {"personas": [{"spec-name": "Ada"}], "denied": ["secret/key.pem"]}
        assert PersonaAnswer.model_validate(dumped) == answer
