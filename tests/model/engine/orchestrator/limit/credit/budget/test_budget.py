from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.budget.exception import (
    SECreditBudgetInvalidRequestsPerMinute,
    SECreditBudgetInvalidTokensPerMinute,
    SEInvalidCreditBudgetException,
)


class TestCreditBudget:
    def test_defaults(self) -> None:
        budget = CreditBudget()
        assert budget.requests_per_minute is None
        assert budget.tokens_per_minute is None
        assert CreditBudget.SECTION == "orchestrator.credit"
        assert CreditBudget.REQUESTS_PER_MINUTE_MIN == 1
        assert CreditBudget.TOKENS_PER_MINUTE_MIN == 1

    def test_full_valid_construction(self) -> None:
        budget = CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000})
        assert budget.requests_per_minute == 30
        assert budget.tokens_per_minute == 1000

    def test_none_becomes_the_default(self) -> None:
        budget = CreditBudget.model_validate({"requests-per-minute": None, "tokens-per-minute": None})
        assert budget == CreditBudget()

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("requests-per-minute", True, SECreditBudgetInvalidRequestsPerMinute),
            ("requests-per-minute", 1.5, SECreditBudgetInvalidRequestsPerMinute),
            ("requests-per-minute", "30", SECreditBudgetInvalidRequestsPerMinute),
            ("requests-per-minute", 0, SECreditBudgetInvalidRequestsPerMinute),
            ("requests-per-minute", -5, SECreditBudgetInvalidRequestsPerMinute),
            ("tokens-per-minute", False, SECreditBudgetInvalidTokensPerMinute),
            ("tokens-per-minute", 1000.0, SECreditBudgetInvalidTokensPerMinute),
            ("tokens-per-minute", "1000", SECreditBudgetInvalidTokensPerMinute),
            ("tokens-per-minute", 0, SECreditBudgetInvalidTokensPerMinute),
            ("tokens-per-minute", -1, SECreditBudgetInvalidTokensPerMinute),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            CreditBudget.model_validate({key: value})

    @pytest.mark.parametrize("key", ["colour", "requests_per_minute", "tokens_per_minute"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data: Dict[str, JsonValue] = {key: 3}
        with pytest.raises(SEHarnessConfigUnknownKey):
            CreditBudget.model_validate(data)

    def test_round_trip(self) -> None:
        budget = CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000})
        dumped = budget.model_dump(by_alias=True)
        assert dumped == {"requests-per-minute": 30, "tokens-per-minute": 1000}
        assert CreditBudget.model_validate(dumped) == budget

    @pytest.mark.parametrize(
        "error",
        [SECreditBudgetInvalidRequestsPerMinute, SECreditBudgetInvalidTokensPerMinute],
    )
    def test_every_exception_is_an_invalid_credit_budget_exception(self, error: Type[SEInvalidModelException]) -> None:
        assert issubclass(error, SEInvalidCreditBudgetException)
        assert issubclass(error, SEInvalidModelException)
