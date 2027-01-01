from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator, model_validator

# First-party imports
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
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
        positive (List[JsonEntry]): The positive scenario, one entry per scenario key, dumped as a mapping.
        negative (Optional[List[JsonEntry]]): The negative scenario, if any, dumped as a mapping.
    """

    rule: str = Field(description="The ID or name of the rule.")
    forbids: bool = Field(default=False, description="Whether the rule forbids an action.")
    positive: List[JsonEntry] = Field(description="The positive scenario.")
    negative: Optional[List[JsonEntry]] = Field(default=None, description="The negative scenario.")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _mapping(value: Union[JsonValue, List[JsonEntry]]) -> Optional[List[JsonEntry]]:
        """Read a non-empty scenario from a mapping or from a list of entries, each key once.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            Optional[List[JsonEntry]]: The entries, in their order, or ``None`` for a refused value.
        """
        items: List[Union[JsonValue, JsonEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        try:
            entries = [JsonEntry.model_validate(item) for item in items]
        except (SEInvalidJsonEntryException, ValidationError):
            return None
        if not entries or len({entry.key for entry in entries}) != len(entries):
            return None
        return entries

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
    def validate_positive(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Check that ``positive`` is a non-empty mapping or list of entries.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            List[JsonEntry]: The entries.

        Raises:
            SEScenarioRuleAnswerInvalidPositive: If the value is no non-empty mapping.
        """
        mapping = cls._mapping(value)
        if mapping is None:
            raise SEScenarioRuleAnswerInvalidPositive(f"Invalid positive: {value!r}.", "Must be a non-empty mapping.")
        return mapping

    @field_validator("negative", mode="before")
    def validate_negative(cls, value: Union[JsonValue, List[JsonEntry]]) -> Optional[List[JsonEntry]]:
        """Check that ``negative`` is a non-empty mapping, a list of entries or ``None``.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            Optional[List[JsonEntry]]: The entries, or ``None``.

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

    @field_serializer("positive")
    def serialize_positive(self, positive: List[JsonEntry]) -> Dict[str, JsonValue]:
        """Write ``positive`` back as the mapping of the scenario.

        Args:
            positive (List[JsonEntry]): The entries of the scenario.

        Returns:
            Dict[str, JsonValue]: The value of each key, in the list's order.
        """
        return {entry.key: entry.value for entry in positive}

    @field_serializer("negative")
    def serialize_negative(self, negative: Optional[List[JsonEntry]]) -> Optional[Dict[str, JsonValue]]:
        """Write ``negative`` back as the mapping of the scenario, keeping ``None``.

        Args:
            negative (Optional[List[JsonEntry]]): The entries of the scenario, if any.

        Returns:
            Optional[Dict[str, JsonValue]]: The value of each key in the list's order, or ``None``.
        """
        if negative is None:
            return None
        return {entry.key: entry.value for entry in negative}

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
