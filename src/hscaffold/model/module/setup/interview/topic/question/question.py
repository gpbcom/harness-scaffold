from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.model.module.setup.interview.topic.question.exception import (
    SETopicQuestionInvalidAddedBy,
    SETopicQuestionInvalidCondition,
    SETopicQuestionInvalidId,
    SETopicQuestionInvalidOptions,
    SETopicQuestionInvalidOwnAnswer,
    SETopicQuestionInvalidText,
)


class TopicQuestion(InterviewModel):
    """One question of a topic, asked with its options, the recommended one first (BR-F11-04).

    Attributes:
        id (str): The ID of the question, such as ``TT-29.1``.
        text (str): The question.
        options (List[TopicOption]): The options, at least one.
        own_answer (bool): Whether the person may type an answer of their own.
        condition (Optional[str]): The condition of the question, or None for the topic's.
        added_by (Optional[str]): The pack that added the question, or None for the engine's own.
    """

    id: str = Field(description="The ID of the question.")
    text: str = Field(description="The question.")
    options: List[TopicOption] = Field(description="The options, the recommended one first.")
    own_answer: bool = Field(default=True, description="Whether the person may type an answer of their own.")
    condition: Optional[str] = Field(default=None, description="The condition of the question.")
    added_by: Optional[str] = Field(default=None, description="The pack that added the question.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check the ID.

        Args:
            value (JsonValue): The raw ID.

        Returns:
            str: The ID.

        Raises:
            SETopicQuestionInvalidId: If it is not a question ID.
        """
        if isinstance(value, str) and TopicCondition.QUESTION_ID.match(value):
            return value
        raise SETopicQuestionInvalidId(f"Invalid id: {value!r}.", "Must look like TT-29.1 or FT-06.2.")

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check the text.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SETopicQuestionInvalidText: If it is not a text.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SETopicQuestionInvalidText(f"Invalid text: {value!r}.", "Must be a text that is not empty.")

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check that the options are a list of at least one.

        Args:
            value (JsonValue): The raw options.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SETopicQuestionInvalidOptions: If it is not a list of at least one option.
        """
        if isinstance(value, list) and value:
            return value
        raise SETopicQuestionInvalidOptions(f"Invalid options: {value!r}.", "Must be a list of at least one option.")

    @field_validator("own_answer", mode="before")
    def validate_own_answer(cls, value: JsonValue) -> bool:
        """Check the own-answer flag.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag, or True for None.

        Raises:
            SETopicQuestionInvalidOwnAnswer: If it is not a bool.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SETopicQuestionInvalidOwnAnswer(f"Invalid own-answer: {value!r}.", "Must be true or false.")

    @field_validator("condition", mode="before")
    def validate_condition(cls, value: JsonValue) -> Optional[str]:
        """Check the condition.

        Args:
            value (JsonValue): The raw condition.

        Returns:
            Optional[str]: The stripped condition, or None.

        Raises:
            SETopicQuestionInvalidCondition: If it is not a valid condition.
        """
        if value is None:
            return None
        if isinstance(value, str) and TopicCondition.is_valid(value):
            return value.strip()
        raise SETopicQuestionInvalidCondition(
            f"Invalid condition: {value!r}.",
            "Must be terms such as gui, existing, module:qa, language:rust or answer:FT-06, joined by and or or.",
        )

    @field_validator("added_by", mode="before")
    def validate_added_by(cls, value: JsonValue) -> Optional[str]:
        """Check the pack that added the question.

        Args:
            value (JsonValue): The raw pack ID.

        Returns:
            Optional[str]: The pack ID, or None.

        Raises:
            SETopicQuestionInvalidAddedBy: If it is not a pack ID.
        """
        if value is None:
            return None
        if isinstance(value, str) and TopicCondition.PACK_ID.match(value):
            return value
        raise SETopicQuestionInvalidAddedBy(
            f"Invalid added-by: {value!r}.",
            "Must be a pack ID in lower case, with digits and hyphens.",
        )

    @model_validator(mode="after")
    def validate_recommended(self) -> TopicQuestion:  # noqa: N804
        """Check that at most one option is recommended, and that it is the first.

        Returns:
            TopicQuestion: The model.

        Raises:
            SETopicQuestionInvalidOptions: If the recommended option is not alone and first.
        """
        flags = [option.recommended for option in self.options]
        if any(flags) and not (flags[0] and flags.count(True) == 1):
            raise SETopicQuestionInvalidOptions(
                f"Invalid options: {[option.label for option in self.options]!r}.",
                "Must hold at most one recommended option, and it must come first.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def topic_id(self) -> str:
        """Return the ID of the topic the question belongs to.

        Returns:
            str: The question ID without its number, such as ``TT-29``.
        """
        return self.id.split(".")[0]

    @property
    def recommended(self) -> Optional[TopicOption]:
        """Return the recommended option.

        Returns:
            Optional[TopicOption]: The first option when it is recommended, else None.
        """
        return self.options[0] if self.options[0].recommended else None
