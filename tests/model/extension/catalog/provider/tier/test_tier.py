from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.provider.tier.exception import (
    SEInvalidProviderTiersException,
    SEProviderTiersInvalidName,
)
from hscaffold.model.extension.catalog.provider.tier.tier import ProviderTiers


class TestProviderTiers:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"strong": "opus", "mid": "sonnet", "light": "haiku"}

    def test_defaults(self) -> None:
        # No field has a default.
        with pytest.raises((SEInvalidProviderTiersException, ValidationError)):
            ProviderTiers.model_validate({})

    def test_full_valid_construction(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderTiers.model_validate({"strong": "  opus ", "mid": "  sonnet ", "light": "  haiku "})

        assert built == ProviderTiers.model_validate(values)
        assert built.strong == "opus"
        assert built.mid == "sonnet"
        assert built.light == "haiku"

    @pytest.mark.parametrize("field", ["strong", "mid", "light"])
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str) -> None:
        # There is no default, so None is refused.
        values[field] = None

        with pytest.raises(SEProviderTiersInvalidName):
            ProviderTiers.model_validate(values)

    @pytest.mark.parametrize("field", ["strong", "mid", "light"])
    def test_a_missing_field_is_refused(self, values: Dict[str, JsonValue], field: str) -> None:
        del values[field]

        with pytest.raises((SEInvalidProviderTiersException, ValidationError)):
            ProviderTiers.model_validate(values)

    @pytest.mark.parametrize("field", ["strong", "mid", "light"])
    @pytest.mark.parametrize("value", ["", "  ", 3, True, ["opus"]])
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], field: str, value: JsonValue) -> None:
        values[field] = value

        with pytest.raises(SEProviderTiersInvalidName):
            ProviderTiers.model_validate(values)

    def test_the_field_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEProviderTiersInvalidName, SEInvalidProviderTiersException)
        assert issubclass(SEInvalidProviderTiersException, SEInvalidModelException)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["extreme"] = "x"

        with pytest.raises(ValidationError):
            ProviderTiers.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderTiers.model_validate(values)

        with pytest.raises(ValidationError):
            built.strong = "other"

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        built = ProviderTiers.model_validate(values)

        assert list(built.model_dump().items()) == list(values.items())
        assert list(built.model_dump(mode="json", by_alias=True).items()) == list(values.items())
        assert ProviderTiers.model_validate(built.model_dump()) == built
        assert ProviderTiers.model_validate_json(built.model_dump_json()) == built

    @pytest.mark.parametrize(
        ("tier", "expected"),
        [
            (AgentTier.STRONG, "opus"),
            (AgentTier.MID, "sonnet"),
            (AgentTier.LIGHT, "haiku"),
        ],
    )
    def test_each_tier_has_its_model(self, values: Dict[str, JsonValue], tier: AgentTier, expected: str) -> None:
        assert ProviderTiers.model_validate(values).model_for(tier) == expected
