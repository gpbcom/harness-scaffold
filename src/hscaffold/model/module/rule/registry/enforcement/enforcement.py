from __future__ import annotations

# Standard library imports
import re
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.registry.enforcement.exception import (
    SERuleEnforcementInvalidEnforcers,
    SERuleEnforcementInvalidRuleId,
)


class RuleEnforcement(BaseModel):
    """The enforcers of one rule.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        rule_id (str): The rule's id, kept as given.
        enforcers (List[Enforcer]): The enforcers of the rule, in the order they were added.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rule_id: str = Field(description="The rule's id.")
    enforcers: List[Enforcer] = Field(default=[], description="The enforcers of the rule, in their order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rule_id", mode="before")
    def validate_rule_id(cls, value: JsonValue) -> str:
        """Check that ``rule_id`` is a rule id, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The rule id.

        Raises:
            SERuleEnforcementInvalidRuleId: If the value is no rule id.
        """
        if isinstance(value, str) and re.fullmatch(RuleEntry.ID_PATTERN, value):
            return value
        raise SERuleEnforcementInvalidRuleId(f"Invalid rule id: {value!r}.", f"Must match {RuleEntry.ID_PATTERN}.")

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: Union[JsonValue, List[Enforcer]]) -> List[Enforcer]:
        """Check that ``enforcers`` is a list of enforcers or of their mappings, ``None`` giving an empty list.

        Args:
            value (Union[JsonValue, List[Enforcer]]): The raw input.

        Returns:
            List[Enforcer]: The enforcers, in their order.

        Raises:
            SERuleEnforcementInvalidEnforcers: If the value is no list or an item is no enforcer.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleEnforcementInvalidEnforcers(f"Invalid enforcers: {value!r}.", "Must be a list of enforcers.")
        enforcers: List[Enforcer] = []
        for item in value:
            try:
                enforcers.append(Enforcer.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleEnforcementInvalidEnforcers(
                    f"Invalid enforcer: {item!r}.", "Must hold a kind, a path and what it does."
                ) from error
        return enforcers
