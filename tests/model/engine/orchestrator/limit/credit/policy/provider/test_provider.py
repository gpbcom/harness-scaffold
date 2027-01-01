from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.exception import (
    SEInvalidProviderBudgetException,
    SEProviderBudgetInvalidBudget,
    SEProviderBudgetInvalidProvider,
)
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget


class TestProviderBudget:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"provider": "anthropic", "budget": {"requests-per-minute": 30, "tokens-per-minute": 1000}}

    def test_defaults(self) -> None:
        assert ProviderBudget.model_fields["provider"].is_required()
        assert ProviderBudget.model_fields["budget"].is_required()

    def test_full_valid_construction(self, values: Dict[str, JsonValue]) -> None:
        entry = ProviderBudget.model_validate(values)
        assert entry.provider == "anthropic"
        assert entry.budget == CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000})

    def test_the_provider_is_stripped_and_a_budget_is_taken_as_it_is(self) -> None:
        budget = CreditBudget.model_validate({})
        entry = ProviderBudget(provider="  openai ", budget=budget)
        assert entry.provider == "openai"
        assert entry.budget == budget

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("provider", SEProviderBudgetInvalidProvider), ("budget", SEProviderBudgetInvalidBudget)],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, JsonValue],
        field: str,
        exception: Type[SEInvalidProviderBudgetException],
    ) -> None:
        with pytest.raises(exception):
            ProviderBudget.model_validate({**values, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("provider", "", SEProviderBudgetInvalidProvider),
            ("provider", "   ", SEProviderBudgetInvalidProvider),
            ("provider", 3, SEProviderBudgetInvalidProvider),
            ("provider", True, SEProviderBudgetInvalidProvider),
            ("budget", "x", SEProviderBudgetInvalidBudget),
            ("budget", 3, SEProviderBudgetInvalidBudget),
            ("budget", [], SEProviderBudgetInvalidBudget),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: Type[SEInvalidProviderBudgetException],
    ) -> None:
        with pytest.raises(exception):
            ProviderBudget.model_validate({**values, field: value})

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            ProviderBudget.model_validate({**values, "colour": "red"})

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        entry = ProviderBudget.model_validate(values)
        assert ProviderBudget.model_validate(entry.model_dump()) == entry
        assert ProviderBudget.model_validate_json(entry.model_dump_json()) == entry

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        entry = ProviderBudget.model_validate(values)
        with pytest.raises(ValidationError):
            entry.provider = "openai"

    @pytest.mark.parametrize("exception", [SEProviderBudgetInvalidBudget, SEProviderBudgetInvalidProvider])
    def test_each_field_exception_is_an_invalid_provider_budget_exception(
        self, exception: Type[SEInvalidProviderBudgetException]
    ) -> None:
        assert issubclass(exception, SEInvalidProviderBudgetException)
        assert issubclass(SEInvalidProviderBudgetException, SEInvalidModelException)
