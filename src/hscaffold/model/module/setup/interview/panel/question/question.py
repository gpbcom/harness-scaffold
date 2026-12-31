from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.question.exception import (
    SEPanelQuestionInvalidOptions,
    SEPanelQuestionInvalidQuestion,
    SEPanelQuestionInvalidReason,
)
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption


class PanelQuestion(InterviewModel):
    """One question an author of the panel answers with, before the engine adds who asked and about what.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        question (str): The question proposed.
        reason (str): Why the author proposes it.
        options (List[QuestionOption]): The options offered.

    Notes:
        - The number of the options and the place of the recommended one are ruled by ``PanelProposal`` (BR-F11-03).
    """

    question: str = Field(description="The question proposed.")
    reason: str = Field(description="Why the author proposes it.")
    options: List[QuestionOption] = Field(description="The options offered.")

    @field_validator("question", mode="before")
    def validate_question(cls, value: JsonValue) -> str:
        """Check that ``question`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPanelQuestionInvalidQuestion: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPanelQuestionInvalidQuestion(f"Invalid question: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPanelQuestionInvalidReason: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPanelQuestionInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check that ``options`` is a list, whose items are then validated one by one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEPanelQuestionInvalidOptions: If the value is no list.
        """
        if not isinstance(value, list):
            raise SEPanelQuestionInvalidOptions(f"Invalid options: {value!r}.", "Must be a list of options.")
        return value
