from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.drawing.fact.exception import (
    SEDrawnFactInvalidSection,
    SEDrawnFactInvalidSource,
    SEDrawnFactInvalidText,
)
from hscaffold.model.module.spec.drawing.fact.fact import DrawnFact


class TestDrawnFact:
    VALID: ClassVar[Dict[str, JsonValue]] = {"section": "Purpose", "text": "The command lists the tickets."}

    def _with(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        return {**self.VALID, **changes}

    def test_defaults(self) -> None:
        fact = DrawnFact.model_validate(self.VALID)

        assert fact.section == "Purpose"
        assert fact.text == "The command lists the tickets."
        assert fact.source is None

    def test_full_valid_construction(self) -> None:
        fact = DrawnFact.model_validate({"section": "  Main flow ", "text": " one\ntwo\r\nthree ", "source": " D54 "})

        assert fact.section == "Main flow"
        assert fact.text == "one two three"
        assert fact.source == "D54"

    def test_none_becomes_the_default(self) -> None:
        assert DrawnFact.model_validate(self._with(source=None)).source is None

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"section": ""}, SEDrawnFactInvalidSection),
            ({"section": "  "}, SEDrawnFactInvalidSection),
            ({"section": True}, SEDrawnFactInvalidSection),
            ({"section": 3}, SEDrawnFactInvalidSection),
            ({"text": ""}, SEDrawnFactInvalidText),
            ({"text": " \n "}, SEDrawnFactInvalidText),
            ({"text": True}, SEDrawnFactInvalidText),
            ({"text": 3}, SEDrawnFactInvalidText),
            ({"source": ""}, SEDrawnFactInvalidSource),
            ({"source": "  "}, SEDrawnFactInvalidSource),
            ({"source": True}, SEDrawnFactInvalidSource),
            ({"source": 3}, SEDrawnFactInvalidSource),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            DrawnFact.model_validate(self._with(**values))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DrawnFact.model_validate(self._with(colour="red"))

    def test_a_fact_is_frozen(self) -> None:
        fact = DrawnFact.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            fact.text = "changed"

    def test_round_trip(self) -> None:
        fact = DrawnFact.model_validate(self._with(source="D54"))

        assert DrawnFact.model_validate(fact.model_dump()) == fact
