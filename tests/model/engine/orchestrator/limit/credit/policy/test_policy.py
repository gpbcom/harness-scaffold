from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.budget.exception import (
    SECreditBudgetInvalidRequestsPerMinute,
    SECreditBudgetInvalidTokensPerMinute,
)
from hscaffold.model.engine.orchestrator.limit.credit.policy.exception import (
    SECreditPolicyInvalidBackoffStep,
    SECreditPolicyInvalidBudgets,
    SEInvalidCreditPolicyException,
)
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget


class TestCreditPolicy:
    def test_defaults(self) -> None:
        policy = CreditPolicy()
        assert policy.budgets == []
        assert CreditPolicy.BACKOFF_START_S == 30.0
        assert CreditPolicy.BACKOFF_S_MAX == 600.0

    def test_full_valid_construction(self) -> None:
        policy = CreditPolicy.model_validate(
            {"budgets": {"anthropic": {"requests-per-minute": 30, "tokens-per-minute": 1000}}}
        )
        assert policy.budgets == [
            ProviderBudget(
                provider="anthropic",
                budget=CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000}),
            )
        ]
        assert isinstance(policy.budgets[0].budget, CreditBudget)

    def test_a_credit_budget_value_is_kept(self) -> None:
        budget = CreditBudget.model_validate({"requests-per-minute": 5})
        policy = CreditPolicy.model_validate({"budgets": {"open-ai": budget}})
        assert policy.budgets == [ProviderBudget(provider="open-ai", budget=budget)]

    @pytest.mark.parametrize("as_mappings", [False, True])
    def test_a_list_of_provider_budgets_is_taken_in_its_order(self, as_mappings: bool) -> None:
        entries = [
            ProviderBudget(provider="openai", budget=CreditBudget.model_validate({"tokens-per-minute": 5})),
            ProviderBudget(provider="anthropic", budget=CreditBudget.model_validate({})),
        ]
        value = [entry.model_dump() for entry in entries] if as_mappings else entries
        assert CreditPolicy.model_validate({"budgets": value}).budgets == entries

    def test_none_becomes_the_default(self) -> None:
        assert CreditPolicy.model_validate({"budgets": None}).budgets == []
        assert CreditPolicy.model_validate({}).budgets == []

    @pytest.mark.parametrize(
        "budgets",
        [
            {"Anthropic": {}},
            {"open_ai": {}},
            {"open ai": {}},
            {"": {}},
            {"-open": {}},
            {"open-": {}},
            "anthropic",
            ["anthropic"],
            3,
            [1],
            [None],
            [{}],
            [{"provider": "open_ai", "budget": {}}],
            [{"provider": "openai", "budget": {}}, {"provider": "openai", "budget": {}}],
        ],
    )
    def test_rejects_bad_values(self, budgets: JsonValue) -> None:
        with pytest.raises(SECreditPolicyInvalidBudgets):
            CreditPolicy.model_validate({"budgets": budgets})

    @pytest.mark.parametrize(
        ("entry", "error"),
        [
            ({"requests-per-minute": 0}, SECreditBudgetInvalidRequestsPerMinute),
            ({"requests-per-minute": True}, SECreditBudgetInvalidRequestsPerMinute),
            ({"tokens-per-minute": -1}, SECreditBudgetInvalidTokensPerMinute),
            ({"tokens-per-minute": "10"}, SECreditBudgetInvalidTokensPerMinute),
        ],
    )
    def test_a_bad_entry_raises_the_exception_of_its_field(
        self, entry: Dict[str, JsonValue], error: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(error):
            CreditPolicy.model_validate({"budgets": {"anthropic": entry}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CreditPolicy.model_validate({"colour": 3})

    def test_round_trip(self) -> None:
        policy = CreditPolicy.model_validate(
            {"budgets": {"anthropic": {"requests-per-minute": 30, "tokens-per-minute": 1000}}}
        )
        dumped = policy.model_dump(by_alias=True)
        assert dumped == {"budgets": {"anthropic": {"requests-per-minute": 30, "tokens-per-minute": 1000}}}
        assert CreditPolicy.model_validate(dumped) == policy

    def test_every_dump_writes_the_mapping_of_harness_yaml_in_its_order(self) -> None:
        written = {
            "budgets": {
                "openai": {"requests-per-minute": None, "tokens-per-minute": 5},
                "anthropic": {"requests-per-minute": 30, "tokens-per-minute": 1000},
            }
        }
        policy = CreditPolicy.model_validate(written)
        assert policy.model_dump() == written
        assert policy.model_dump(mode="json", by_alias=True) == written
        assert policy.model_dump_json() == json.dumps(written, separators=(",", ":"))
        assert CreditPolicy.model_validate_json(policy.model_dump_json()) == policy

    def test_budget_for_a_known_provider_gives_its_budget(self) -> None:
        policy = CreditPolicy.model_validate({"budgets": {"anthropic": {"requests-per-minute": 30}}})
        assert policy.budget_for("anthropic") == CreditBudget.model_validate({"requests-per-minute": 30})

    def test_budget_for_an_unknown_provider_is_none(self) -> None:
        assert CreditPolicy.model_validate({"budgets": {"anthropic": {}}}).budget_for("openai") is None
        assert CreditPolicy().budget_for("anthropic") is None

    @pytest.mark.parametrize(
        ("step", "expected"),
        [(0, 30.0), (1, 60.0), (2, 120.0), (3, 240.0), (4, 480.0), (5, 600.0), (6, 600.0), (50, 600.0)],
    )
    def test_the_backoff_doubles_up_to_ten_minutes(self, step: int, expected: float) -> None:
        assert CreditPolicy().backoff_s(step) == expected

    def test_the_backoff_of_a_huge_step_does_not_overflow(self) -> None:
        assert CreditPolicy().backoff_s(100_000) == 600.0

    @pytest.mark.parametrize("step", [-1, True, False])
    def test_a_bad_backoff_step_is_refused(self, step: int) -> None:
        with pytest.raises(SECreditPolicyInvalidBackoffStep):
            CreditPolicy().backoff_s(step)

    @pytest.mark.parametrize("error", [SECreditPolicyInvalidBackoffStep, SECreditPolicyInvalidBudgets])
    def test_every_exception_is_an_invalid_credit_policy_exception(self, error: Type[SEInvalidModelException]) -> None:
        assert issubclass(error, SEInvalidCreditPolicyException)
        assert issubclass(error, SEInvalidModelException)
