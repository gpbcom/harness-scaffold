from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.extension.catalog.provider.reasoning.exception import (
    SEInvalidProviderReasoningException,
    SEProviderReasoningInvalidSetting,
)
from hscaffold.model.extension.catalog.provider.reasoning.reasoning import ProviderReasoning


class TestProviderReasoning:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"low": "low", "medium": "medium", "high": "high"}

    def test_defaults(self) -> None:
        # No field has a default.
        with pytest.raises((SEInvalidProviderReasoningException, ValidationError)):
            ProviderReasoning.model_validate({})

    def test_full_valid_construction(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderReasoning.model_validate({"low": "  low ", "medium": "  medium ", "high": "  high "})

        assert built == ProviderReasoning.model_validate(values)
        assert built.low == "low"
        assert built.medium == "medium"
        assert built.high == "high"

    @pytest.mark.parametrize("field", ["low", "medium", "high"])
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str) -> None:
        # There is no default, so None is refused.
        values[field] = None

        with pytest.raises(SEProviderReasoningInvalidSetting):
            ProviderReasoning.model_validate(values)

    @pytest.mark.parametrize("field", ["low", "medium", "high"])
    def test_a_missing_field_is_refused(self, values: Dict[str, JsonValue], field: str) -> None:
        del values[field]

        with pytest.raises((SEInvalidProviderReasoningException, ValidationError)):
            ProviderReasoning.model_validate(values)

    @pytest.mark.parametrize("field", ["low", "medium", "high"])
    @pytest.mark.parametrize("value", ["", "  ", True, False, 1.5, ["low"]])
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], field: str, value: JsonValue) -> None:
        values[field] = value

        with pytest.raises(SEProviderReasoningInvalidSetting):
            ProviderReasoning.model_validate(values)

    def test_the_field_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEProviderReasoningInvalidSetting, SEInvalidProviderReasoningException)
        assert issubclass(SEInvalidProviderReasoningException, SEInvalidModelException)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["extreme"] = "x"

        with pytest.raises(ValidationError):
            ProviderReasoning.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderReasoning.model_validate(values)

        with pytest.raises(ValidationError):
            built.low = "other"

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderReasoning.model_validate(values)

        assert list(built.model_dump().items()) == list(values.items())
        assert list(built.model_dump(mode="json", by_alias=True).items()) == list(values.items())
        assert ProviderReasoning.model_validate(built.model_dump()) == built
        assert ProviderReasoning.model_validate_json(built.model_dump_json()) == built

    @pytest.mark.parametrize(
        ("level", "expected"),
        [
            (ReasoningLevel.LOW, "low"),
            (ReasoningLevel.MEDIUM, "medium"),
            (ReasoningLevel.HIGH, "high"),
        ],
    )
    def test_each_level_has_its_setting(
        self, values: Dict[str, JsonValue], level: ReasoningLevel, expected: str
    ) -> None:
        assert ProviderReasoning.model_validate(values).setting_for(level) == expected

    def test_a_whole_number_is_stored_as_its_decimal_string(self) -> None:
        reasoning = ProviderReasoning.model_validate({"low": 1024, "medium": 4096, "high": 16384})

        assert reasoning.model_dump() == {"low": "1024", "medium": "4096", "high": "16384"}
