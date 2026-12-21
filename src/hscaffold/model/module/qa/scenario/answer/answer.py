from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.answer.exception import (
    SEScenarioAnswerDuplicateRule,
    SEScenarioAnswerEmpty,
    SEScenarioAnswerInvalidAmbiguity,
    SEScenarioAnswerInvalidRules,
)
from hscaffold.model.module.qa.scenario.answer.rule.rule import ScenarioRuleAnswer


class ScenarioAnswer(QaModel):
    """The structured answer of one compiler agent for one specification item.

    Attributes:
        rules (List[ScenarioRuleAnswer]): The rules of the item, each with its scenarios.
        ambiguity (Optional[ScenarioAmbiguity]): The question the specifications leave open.
    """

    rules: List[ScenarioRuleAnswer] = Field(default=[], description="The rules of the item.")
    ambiguity: Optional[ScenarioAmbiguity] = Field(
        default=None, description="The question the specifications leave open."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> JsonValue:
        """Check that ``rules`` is a list of mappings or rule answers, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items pydantic builds into rule answers.

        Raises:
            SEScenarioAnswerInvalidRules: If the value is no list, or an item is neither a mapping nor a rule answer.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(
            not isinstance(item, (dict, ScenarioRuleAnswer)) for item in value
        ):
            raise SEScenarioAnswerInvalidRules(f"Invalid rules: {value!r}.", "Must be a list of mappings.")
        return list(value)

    @field_validator("ambiguity", mode="before")
    def validate_ambiguity(cls, value: JsonValue) -> Optional[ScenarioAmbiguity]:
        """Check that ``ambiguity`` is a mapping, a ScenarioAmbiguity or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ScenarioAmbiguity]: The ambiguity, or ``None``.

        Raises:
            SEScenarioAnswerInvalidAmbiguity: If the value is neither a mapping nor a ScenarioAmbiguity.
        """
        if value is None or isinstance(value, ScenarioAmbiguity):
            return value
        try:
            return ScenarioAmbiguity.model_validate(value)
        except (ValidationError, SEInvalidModelException) as error:
            raise SEScenarioAnswerInvalidAmbiguity(
                f"Invalid ambiguity: {value!r}.", "Must be a valid mapping."
            ) from error

    @model_validator(mode="after")
    def validate_answer(self) -> ScenarioAnswer:  # noqa: N804
        """Check the rules across fields.

        Returns:
            ScenarioAnswer: The answer itself.

        Raises:
            SEScenarioAnswerEmpty: If the answer holds no rule and no ambiguity.
            SEScenarioAnswerDuplicateRule: If two rules have the same name.
        """
        if not self.rules and self.ambiguity is None:
            raise SEScenarioAnswerEmpty("Invalid answer: no rule and no ambiguity.", "Must hold one of them.")
        names = [item.rule for item in self.rules]
        if len(set(names)) != len(names):
            raise SEScenarioAnswerDuplicateRule(f"Invalid rules: {names!r}.", "Must name each rule once.")
        return self
