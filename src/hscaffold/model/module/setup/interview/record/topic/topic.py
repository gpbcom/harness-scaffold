from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.exception import (
    SEInterviewTopicDuplicateAnswer,
    SEInterviewTopicForeignAnswer,
    SEInterviewTopicInvalidAnswers,
    SEInterviewTopicInvalidId,
    SEInterviewTopicInvalidPart,
    SEInterviewTopicInvalidReason,
    SEInterviewTopicInvalidState,
    SEInterviewTopicInvalidTitle,
    SEInterviewTopicNoReason,
)


class InterviewTopic(BaseModel):
    """One topic of the interview, with its answers.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The topic's id, with no whitespace and no dot.
        title (str): The topic's title.
        part (InterviewPart): The part of the interview the topic belongs to.
        state (TopicState): The state of the topic.
        reason (Optional[str]): Why the topic is open or not applicable.
        answers (List[InterviewAnswer]): The answers of the topic.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    id: str = Field(description="The topic's id, with no whitespace and no dot.")
    title: str = Field(description="The topic's title.")
    part: InterviewPart = Field(description="The part of the interview the topic belongs to.")
    state: TopicState = Field(default=TopicState.PENDING, description="The state of the topic.")
    reason: Optional[str] = Field(default=None, description="Why the topic is open or not applicable.")
    answers: List[InterviewAnswer] = Field(default=[], description="The answers of the topic.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` holds no whitespace and no dot, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEInterviewTopicInvalidId: If the value is no string, is empty, or holds whitespace or a dot.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "." in text or any(char.isspace() for char in text):
            raise SEInterviewTopicInvalidId(
                f"Invalid id: {value!r}.", "Must be a non-empty string with no whitespace and no dot."
            )
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewTopicInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewTopicInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("part", mode="before")
    def validate_part(cls, value: JsonValue) -> InterviewPart:
        """Check that ``part`` is a InterviewPart or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InterviewPart: The member.

        Raises:
            SEInterviewTopicInvalidPart: If the value is no InterviewPart.
        """
        if isinstance(value, InterviewPart):
            return value
        allowed = [member.value for member in InterviewPart]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return InterviewPart(text)
        raise SEInterviewTopicInvalidPart(f"Invalid part: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> TopicState:
        """Check that ``state`` is a TopicState or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            TopicState: The member.

        Raises:
            SEInterviewTopicInvalidState: If the value is no TopicState.
        """
        if value is None:
            return TopicState.PENDING
        if isinstance(value, TopicState):
            return value
        allowed = [member.value for member in TopicState]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return TopicState(text)
        raise SEInterviewTopicInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewTopicInvalidReason: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewTopicInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("answers", mode="before")
    def validate_answers(cls, value: JsonValue) -> JsonValue:
        """Check that ``answers`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEInterviewTopicInvalidAnswers: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEInterviewTopicInvalidAnswers(f"Invalid answers: {value!r}.", "Must be a list of answers.")
        return value

    @model_validator(mode="after")
    def validate_topic(self) -> InterviewTopic:  # noqa: N804
        """Check the reason of the state and the answers.

        Returns:
            InterviewTopic: The topic, unchanged.

        Raises:
            SEInterviewTopicNoReason: If an open or not-applicable topic has no ``reason``.
            SEInterviewTopicForeignAnswer: If an answer belongs to another topic.
            SEInterviewTopicDuplicateAnswer: If two answers share one ``id``.
        """
        if self.state in (TopicState.OPEN, TopicState.NOT_APPLICABLE) and self.reason is None:
            raise SEInterviewTopicNoReason(
                f"Invalid reason: None for the {self.state.value} topic {self.id!r}.", "Must say why."
            )
        seen = set()
        for item in self.answers:
            if item.topic_id != self.id:
                raise SEInterviewTopicForeignAnswer(
                    f"Invalid answers[].id: {item.id!r} is not an answer of {self.id!r}.",
                    "Must start with the topic id.",
                )
            if item.id in seen:
                raise SEInterviewTopicDuplicateAnswer(
                    f"Invalid answers[].id: {item.id!r} is listed twice.", "Must list each answer once."
                )
            seen.add(item.id)
        return self
