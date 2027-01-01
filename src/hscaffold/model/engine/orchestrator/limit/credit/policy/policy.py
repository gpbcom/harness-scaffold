from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.policy.exception import (
    SECreditPolicyInvalidBackoffStep,
    SECreditPolicyInvalidBudgets,
)
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget


class CreditPolicy(BaseModel):
    """The ``orchestrator.credit`` section: the budget of each provider, and the back-off after a rate-limit answer.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        BACKOFF_START_S (ClassVar[float]): The first back-off, in seconds.
        BACKOFF_S_MAX (ClassVar[float]): The longest back-off, in seconds.
        PROVIDER_ID (ClassVar[re.Pattern[str]]): The shape of a provider id, in kebab-case (D38).
        budgets (List[ProviderBudget]): The budget of each provider, dumped as the mapping of provider id to
            budget.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    BACKOFF_START_S: ClassVar[float] = 30.0
    BACKOFF_S_MAX: ClassVar[float] = 600.0
    PROVIDER_ID: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

    budgets: List[ProviderBudget] = Field(default_factory=list, description="The budget of each provider.")

    @field_validator("budgets", mode="before")
    def validate_budgets(cls, value: Union[JsonValue, List[ProviderBudget]]) -> List[ProviderBudget]:
        """Check the budgets of the providers.

        Args:
            value (Union[JsonValue, List[ProviderBudget]]): The mapping of provider id to budget or to
                ``CreditBudget``, or a list of ``ProviderBudget`` or of their mappings.

        Returns:
            List[ProviderBudget]: The budgets in the order given, empty by default.

        Raises:
            SECreditPolicyInvalidBudgets: If it is no mapping or list, an item of the list is invalid, a key is not
                a provider id or a provider is given twice.
        """
        if value is None:
            return []
        message = "Must be a mapping from each provider id to its budget."
        if isinstance(value, dict):
            budgets: List[ProviderBudget] = []
            for key, entry in value.items():
                if not isinstance(key, str) or not CreditPolicy.PROVIDER_ID.match(key):
                    raise SECreditPolicyInvalidBudgets(
                        f"Invalid budgets provider: {key!r}.",
                        "Must be lowercase words joined by hyphens.",
                    )
                budget = entry if isinstance(entry, CreditBudget) else CreditBudget.model_validate(entry)
                budgets.append(ProviderBudget(provider=key, budget=budget))
        elif isinstance(value, list):
            try:
                budgets = [ProviderBudget.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SECreditPolicyInvalidBudgets(f"Invalid budgets: {value!r}.", message) from error
            if not all(CreditPolicy.PROVIDER_ID.match(item.provider) for item in budgets):
                raise SECreditPolicyInvalidBudgets(
                    f"Invalid budgets provider: {value!r}.",
                    "Must be lowercase words joined by hyphens.",
                )
        else:
            raise SECreditPolicyInvalidBudgets(f"Invalid budgets: {value!r}.", message)
        if len({item.provider for item in budgets}) != len(budgets):
            raise SECreditPolicyInvalidBudgets(f"Invalid budgets: {value!r}.", "Must give each provider once.")
        return budgets

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_serializer("budgets")
    def serialize_budgets(self, budgets: List[ProviderBudget]) -> Dict[str, CreditBudget]:
        """Write ``budgets`` back as the mapping of provider id to budget.

        Args:
            budgets (List[ProviderBudget]): The budgets of the providers.

        Returns:
            Dict[str, CreditBudget]: The budget of each provider, in the list's order.
        """
        return {item.provider: item.budget for item in budgets}

    def budget_for(self, provider: str) -> Optional[CreditBudget]:
        """Give the budget of a provider.

        Args:
            provider (str): The provider id.

        Returns:
            Optional[CreditBudget]: Its budget, or ``None`` when the policy has none for it.
        """
        return next((item.budget for item in self.budgets if item.provider == provider), None)

    def backoff_s(self, step: int) -> float:
        """Give the back-off after a rate-limit answer that gives no delay.

        Args:
            step (int): The number of rate-limit answers in a row so far, from 0.

        Returns:
            float: The seconds to wait, doubling from the first back-off up to the longest.

        Raises:
            SECreditPolicyInvalidBackoffStep: If the step is a bool or negative.
        """
        if not isinstance(step, int) or isinstance(step, bool) or step < 0:
            raise SECreditPolicyInvalidBackoffStep(
                f"Invalid back-off step: {step!r}.",
                "Must be an integer of at least 0.",
            )
        return min(CreditPolicy.BACKOFF_START_S * 2 ** min(step, 32), CreditPolicy.BACKOFF_S_MAX)
