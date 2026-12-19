from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.pack.off.exception import SERuleOffInvalidReason, SERuleOffInvalidRule


class RuleOff(BaseModel):
    """One rule a pack turns off, with the reason.

    Attributes:
        RULE_PATTERN (ClassVar[str]): The pattern a rule matches, a rule id or a kebab-case rule name.
        rule (str): The rule id, or the kebab-case name of a language pack's rule.
        reason (str): Why the rule is off.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    RULE_PATTERN: ClassVar[str] = r"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$"

    rule: str = Field(description="The rule id, or the kebab-case name of a language pack's rule.")
    reason: str = Field(description="Why the rule is off.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> str:
        """Check that ``rule`` is a rule id or a kebab-case name.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped rule.

        Raises:
            SERuleOffInvalidRule: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.fullmatch(cls.RULE_PATTERN, text) is None:
            raise SERuleOffInvalidRule(f"Invalid rule: {value!r}.", f"Must match {cls.RULE_PATTERN}.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a non-blank string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped reason.

        Raises:
            SERuleOffInvalidReason: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERuleOffInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-blank string.")
        return value.strip()
