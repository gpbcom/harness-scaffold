from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.language_packs.rules.exceptions import (
    SEPackRuleInvalidEnforcers,
    SEPackRuleInvalidName,
    SEPackRuleInvalidStatement,
)


class PackRule(BaseModel):
    """One rule a language pack declares for the code it scans.

    Attributes:
        model_config (ConfigDict): Forbids unknown keys and freezes the model.
        NAME_PATTERN (ClassVar[str]): The kebab-case pattern a rule's name matches.
        name (str): The kebab-case name of the rule.
        statement (str): What the rule requires.
        enforcers (List[str]): The commands or convention tests that enforce the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    name: str = Field(description="The kebab-case name of the rule.")
    statement: str = Field(description="What the rule requires.")
    enforcers: List[str] = Field(description="The commands or convention tests that enforce the rule.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is kebab-case.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The stripped name.

        Raises:
            SEPackRuleInvalidName: If the value is not a kebab-case string.
        """
        if isinstance(value, str) and re.match(cls.NAME_PATTERN, value.strip()):
            return value.strip()
        raise SEPackRuleInvalidName(
            f"Invalid name: {value!r}.",
            f"Must match {cls.NAME_PATTERN}.",
        )

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> JsonValue:
        """Check that the statement is a non-empty string.

        Args:
            value (JsonValue): The raw statement.

        Returns:
            JsonValue: The stripped statement.

        Raises:
            SEPackRuleInvalidStatement: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPackRuleInvalidStatement(
            f"Invalid statement: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: JsonValue) -> JsonValue:
        """Check that the enforcers are a non-empty list of distinct, stripped, non-empty strings.

        Args:
            value (JsonValue): The raw enforcers.

        Returns:
            JsonValue: The enforcers.

        Raises:
            SEPackRuleInvalidEnforcers: If the value is not such a list.
        """
        if (
            isinstance(value, list)
            and value
            and all(isinstance(item, str) and item and item == item.strip() for item in value)
            and len(set(value)) == len(value)
        ):
            return value
        raise SEPackRuleInvalidEnforcers(
            f"Invalid enforcers: {value!r}.",
            "Must be a non-empty list of distinct, non-empty, stripped strings.",
        )
