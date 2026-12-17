from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.registry.source.range.exception import (
    SEEngineRangeInvalidText,
    SEEngineRangeInvalidVersion,
    SEInvalidEngineRangeException,
)
from hscaffold.model.extension.registry.source.range.range import EngineRange


class TestEngineRange:
    def test_defaults(self) -> None:
        assert EngineRange.OPERATORS == (">=", "<=", "==", "!=", ">", "<")
        with pytest.raises(ValidationError):
            EngineRange.model_validate({})

    def test_full_valid_construction(self) -> None:
        assert EngineRange(text=">=0.4,<0.6").text == ">=0.4,<0.6"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEEngineRangeInvalidText):
            EngineRange.model_validate({"text": None})

    @pytest.mark.parametrize(
        "value",
        [5, True, "", "   ", ">=0.4,", ",<0.6", "0.4", ">=", ">=abc", ">=0.4.x", ">=0..4", "=>0.4", ">=0.4,0.6"],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEEngineRangeInvalidText):
            EngineRange.model_validate({"text": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EngineRange.model_validate({"text": ">=0.4", "colour": "red"})

    def test_round_trip(self) -> None:
        engine_range = EngineRange(text=">=0.4,<0.6")

        dumped: Dict[str, JsonValue] = engine_range.model_dump(mode="json")

        assert EngineRange.model_validate(dumped) == engine_range

    def test_the_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEEngineRangeInvalidText, SEInvalidEngineRangeException)
        assert issubclass(SEEngineRangeInvalidVersion, SEInvalidEngineRangeException)
        assert issubclass(SEInvalidEngineRangeException, SEInvalidModelException)

    def test_a_range_cannot_be_changed_after_construction(self) -> None:
        engine_range = EngineRange(text=">=0.4")

        with pytest.raises(ValidationError):
            engine_range.text = ">=0.5"

    @pytest.mark.parametrize(
        ("raw", "kept"),
        [(">= 0.4, <0.6", ">=0.4,<0.6"), ("  >=0.4 ,  < 0.6 ", ">=0.4,<0.6"), ("== 1.2.0", "==1.2.0")],
    )
    def test_spaces_are_normalised_away(self, raw: str, kept: str) -> None:
        assert EngineRange(text=raw).text == kept

    @pytest.mark.parametrize(
        ("text", "version", "expected"),
        [
            (">=0.4,<0.6", "0.4", True),
            (">=0.4,<0.6", "0.5.3", True),
            (">=0.4,<0.6", "0.4.0", True),
            (">=0.4,<0.6", "0.6", False),
            (">=0.4,<0.6", "0.3.9", False),
            (">=0.1.0", "0.1.0.dev0", True),
            ("<0.1.0", "0.1.0.dev0", False),
            ("==1.2.0", "1.2.0", True),
            ("==1.2.0", "1.2", True),
            ("==1.2.0", "1.2.1", False),
            ("!=1.2.0", "1.2.0", False),
            ("!=1.2.0", "1.3.0", True),
            ("<=1.0", "1.0.0", True),
            (">1.0", "1.0.0", False),
            (">1.0", "1.0.1", True),
        ],
    )
    def test_contains_checks_every_clause(self, text: str, version: str, expected: bool) -> None:
        assert EngineRange(text=text).contains(version) is expected

    @pytest.mark.parametrize("version", ["", "v0.4", "dev", ".4", "-1"])
    def test_an_engine_version_without_a_leading_digit_is_refused(self, version: str) -> None:
        with pytest.raises(SEEngineRangeInvalidVersion):
            EngineRange(text=">=0.4").contains(version)
