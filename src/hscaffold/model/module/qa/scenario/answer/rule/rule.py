from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.answer.rule.exception import (
    SEScenarioRuleAnswerInvalidForbids,
    SEScenarioRuleAnswerInvalidNegative,
    SEScenarioRuleAnswerInvalidPositive,
    SEScenarioRuleAnswerInvalidRule,
    SEScenarioRuleAnswerNoNegative,
)


class ScenarioRuleAnswer(QaModel):
    """One rule of the answer of a compiler agent.

    Attributes:
        rule (str): The ID or name of the rule.
        forbids (bool): Whether the rule forbids an action.
        positive (Dict[str, JsonValue]): The positive scenario, a non-empty mapping of scenario keys.
        negative (Optional[Dict[str, JsonValue]]): The negative scenario mapping, if any.
    """

    rule: str = Field(description="The ID or name of the rule.")
    forbids: bool = Field(default=False, description="Whether the rule forbids an action.")
    positive: Dict[str, JsonValue] = Field(description="The positive scenario.")
    negative: Optional[Dict[str, JsonValue]] = Field(default=None, description="The negative scenario.")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _mapping(value: JsonValue) -> Optional[Dict[str, JsonValue]]:
        """Check a non-empty mapping with string keys.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, JsonValue]]: The mapping, or ``None`` for a refused value.
        """
        if not isinstance(value, dict) or not value:
            return None
        if any(not isinstance(key, str) for key in value):
            return None
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> str:
        """Check that ``rule`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped rule.

        Raises:
            SEScenarioRuleAnswerInvalidRule: If the value is no non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEScenarioRuleAnswerInvalidRule(f"Invalid rule: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("forbids", mode="before")
    def validate_forbids(cls, value: JsonValue) -> bool:
        """Check that ``forbids`` is a bool, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEScenarioRuleAnswerInvalidForbids: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEScenarioRuleAnswerInvalidForbids(f"Invalid forbids: {value!r}.", "Must be a bool.")
        return value

    @field_validator("positive", mode="before")
    def validate_positive(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``positive`` is a non-empty mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            SEScenarioRuleAnswerInvalidPositive: If the value is no non-empty mapping.
        """
        mapping = cls._mapping(value)
        if mapping is None:
            raise SEScenarioRuleAnswerInvalidPositive(f"Invalid positive: {value!r}.", "Must be a non-empty mapping.")
        return mapping

    @field_validator("negative", mode="before")
    def validate_negative(cls, value: JsonValue) -> Optional[Dict[str, JsonValue]]:
        """Check that ``negative`` is a non-empty mapping or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, JsonValue]]: The mapping, or ``None``.

        Raises:
            SEScenarioRuleAnswerInvalidNegative: If the value is neither ``None`` nor a non-empty mapping.
        """
        if value is None:
            return None
        mapping = cls._mapping(value)
        if mapping is None:
            raise SEScenarioRuleAnswerInvalidNegative(
                f"Invalid negative: {value!r}.", "Must be a non-empty mapping or None."
            )
        return mapping

    @model_validator(mode="after")
    def validate_rule_answer(self) -> ScenarioRuleAnswer:  # noqa: N804
        """Check the rules across fields.

        Returns:
            ScenarioRuleAnswer: The answer itself.

        Raises:
            SEScenarioRuleAnswerNoNegative: If the rule forbids an action and has no negative scenario.
        """
        if self.forbids and self.negative is None:
            raise SEScenarioRuleAnswerNoNegative(
                f"Invalid negative: None for the forbidding rule {self.rule!r}.", "Must be a non-empty mapping."
            )
        return self
