from __future__ import annotations

# Standard library imports
from typing import Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.exception import (
    SEProviderBudgetInvalidBudget,
    SEProviderBudgetInvalidProvider,
)


class ProviderBudget(BaseModel):
    """The budget of one provider, where a policy would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        provider (str): The provider id.
        budget (CreditBudget): The budget of the provider.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str = Field(description="The provider id.")
    budget: CreditBudget = Field(description="The budget of the provider.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> str:
        """Check that ``provider`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped provider id.

        Raises:
            SEProviderBudgetInvalidProvider: If the value is no string or is empty once stripped.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEProviderBudgetInvalidProvider(f"Invalid provider: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("budget", mode="before")
    def validate_budget(cls, value: Union[JsonValue, CreditBudget]) -> CreditBudget:
        """Check that ``budget`` is a credit budget or its mapping.

        Args:
            value (Union[JsonValue, CreditBudget]): The raw input.

        Returns:
            CreditBudget: The budget.

        Raises:
            SEProviderBudgetInvalidBudget: If the value is no valid budget.
        """
        try:
            return CreditBudget.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SEProviderBudgetInvalidBudget(f"Invalid budget: {value!r}.", "Must be a credit budget.") from error
