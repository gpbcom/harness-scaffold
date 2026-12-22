from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.model.module.rule.efficiency.finding.exception import (
    SEEfficiencyFindingInvalidLine,
    SEEfficiencyFindingInvalidMessage,
    SEEfficiencyFindingInvalidSection,
    SEEfficiencyFindingInvalidSubject,
    SEInvalidEfficiencyFindingException,
)
from hscaffold.model.module.rule.efficiency.finding.finding import EfficiencyFinding


class TestEfficiencyFinding:
    def test_defaults(self) -> None:
        finding = EfficiencyFinding.model_validate({"subject": "not known", "message": "A figure is missing."})

        assert finding.section is None
        assert finding.line == 0
        assert finding.subject == "not known"
        assert finding.message == "A figure is missing."

    def test_full_valid_construction(self) -> None:
        finding = EfficiencyFinding.model_validate(
            {"section": "tokens", "line": 12, "subject": " lever ", "message": " Is unknown. "}
        )

        assert finding.section is EfficiencySection.TOKENS
        assert finding.line == 12
        assert finding.subject == "lever"
        assert finding.message == "Is unknown."

    def test_an_enum_member_is_accepted_as_a_section(self) -> None:
        finding = EfficiencyFinding.model_validate({"section": EfficiencySection.GAPS, "subject": "a", "message": "b"})

        assert finding.section is EfficiencySection.GAPS

    def test_none_becomes_the_default(self) -> None:
        finding = EfficiencyFinding.model_validate({"section": None, "line": None, "subject": "a", "message": "b"})

        assert finding.section is None
        assert finding.line == 0

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("section", "nope", SEEfficiencyFindingInvalidSection),
            ("section", "person_load", SEEfficiencyFindingInvalidSection),
            ("section", 5, SEEfficiencyFindingInvalidSection),
            ("section", True, SEEfficiencyFindingInvalidSection),
            ("section", "", SEEfficiencyFindingInvalidSection),
            ("line", True, SEEfficiencyFindingInvalidLine),
            ("line", -1, SEEfficiencyFindingInvalidLine),
            ("line", "3", SEEfficiencyFindingInvalidLine),
            ("line", 1.5, SEEfficiencyFindingInvalidLine),
            ("subject", "", SEEfficiencyFindingInvalidSubject),
            ("subject", "   ", SEEfficiencyFindingInvalidSubject),
            ("subject", 5, SEEfficiencyFindingInvalidSubject),
            ("subject", None, SEEfficiencyFindingInvalidSubject),
            ("message", "", SEEfficiencyFindingInvalidMessage),
            ("message", "   ", SEEfficiencyFindingInvalidMessage),
            ("message", 5, SEEfficiencyFindingInvalidMessage),
            ("message", None, SEEfficiencyFindingInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"subject": "a", "message": "b"}
        data[field] = value

        with pytest.raises(exception):
            EfficiencyFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEEfficiencyFindingInvalidLine,
            SEEfficiencyFindingInvalidMessage,
            SEEfficiencyFindingInvalidSection,
            SEEfficiencyFindingInvalidSubject,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEfficiencyFindingException)
        assert issubclass(SEInvalidEfficiencyFindingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EfficiencyFinding.model_validate({"subject": "a", "message": "b", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        finding = EfficiencyFinding.model_validate({"subject": "a", "message": "b"})

        with pytest.raises(ValidationError):
            finding.line = 2

    def test_round_trip(self) -> None:
        finding = EfficiencyFinding.model_validate({"section": "levers", "line": 7, "subject": "a", "message": "b"})

        assert EfficiencyFinding.model_validate(finding.model_dump()) == finding
        assert EfficiencyFinding.model_validate_json(finding.model_dump_json()) == finding
