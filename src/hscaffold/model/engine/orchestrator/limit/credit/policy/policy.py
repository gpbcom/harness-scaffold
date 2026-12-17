from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.policy.exception import (
    SECreditPolicyInvalidBackoffStep,
    SECreditPolicyInvalidBudgets,
)


class CreditPolicy(BaseModel):
    """The ``orchestrator.credit`` section: the budget of each provider, and the back-off after a rate-limit answer.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        BACKOFF_START_S (ClassVar[float]): The first back-off, in seconds.
        BACKOFF_S_MAX (ClassVar[float]): The longest back-off, in seconds.
        PROVIDER_ID (ClassVar[re.Pattern[str]]): The shape of a provider id, in kebab-case (D38).
        budgets (Dict[str, CreditBudget]): The budget of each provider, by provider id.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    BACKOFF_START_S: ClassVar[float] = 30.0
    BACKOFF_S_MAX: ClassVar[float] = 600.0
    PROVIDER_ID: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

    budgets: Dict[str, CreditBudget] = Field(
        default_factory=dict, description="The budget of each provider, by provider id."
    )

    @field_validator("budgets", mode="before")
    def validate_budgets(cls, value: JsonValue) -> Dict[str, CreditBudget]:
        """Check the budgets of the providers.

        Args:
            value (JsonValue): The raw mapping, or a mapping of ``CreditBudget``.

        Returns:
            Dict[str, CreditBudget]: The budgets by provider id, empty by default.

        Raises:
            SECreditPolicyInvalidBudgets: If it is not a mapping, or a key is not a provider id.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SECreditPolicyInvalidBudgets(
                f"Invalid budgets: {value!r}.",
                "Must be a mapping from each provider id to its budget.",
            )
        budgets: Dict[str, CreditBudget] = {}
        for key, entry in value.items():
            if not isinstance(key, str) or not CreditPolicy.PROVIDER_ID.match(key):
                raise SECreditPolicyInvalidBudgets(
                    f"Invalid budgets provider: {key!r}.",
                    "Must be lowercase words joined by hyphens.",
                )
            budgets[key] = entry if isinstance(entry, CreditBudget) else CreditBudget.model_validate(entry)
        return budgets

    ############################
    # Publicly Exposed Methods #
    ############################

    def budget_for(self, provider: str) -> Optional[CreditBudget]:
        """Give the budget of a provider.

        Args:
            provider (str): The provider id.

        Returns:
            Optional[CreditBudget]: Its budget, or ``None`` when the policy has none for it.
        """
        return self.budgets.get(provider)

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
