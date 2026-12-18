from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.question.exception import (
    SEInterviewQuestionDuplicateOption,
    SEInterviewQuestionInvalidHarnessKey,
    SEInterviewQuestionInvalidId,
    SEInterviewQuestionInvalidOptions,
    SEInterviewQuestionInvalidPart,
    SEInterviewQuestionInvalidPosition,
    SEInterviewQuestionInvalidText,
    SEInterviewQuestionInvalidTopicId,
    SEInterviewQuestionInvalidTopicTitle,
    SEInterviewQuestionInvalidTotal,
    SEInterviewQuestionOptionCount,
    SEInterviewQuestionOptionOrder,
)
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart


class InterviewQuestion(BaseModel):
    """One question as the screen asks it, with its options.

    Attributes:
        OPTIONS_MIN (ClassVar[int]): The fewest options of a question that has any.
        OPTIONS_MAX (ClassVar[int]): The most options of a question.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The id of the question, ``<topic id>.<n>``.
        topic_id (str): The id of the topic the question belongs to.
        topic_title (str): The title of the topic.
        part (InterviewPart): The part of the interview the topic belongs to.
        position (int): The rank of the topic in its part, at least 1.
        total (int): The number of topics of the part, at least 1.
        text (str): The text of the question.
        options (List[QuestionOption]): The options, none for a free answer only.
        harness_key (Optional[str]): The key of ``harness.yaml`` the answer fills, if any.
    """

    OPTIONS_MIN: ClassVar[int] = 2
    OPTIONS_MAX: ClassVar[int] = 4

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    id: str = Field(description="The id of the question, <topic id>.<n>.")
    topic_id: str = Field(description="The id of the topic the question belongs to.")
    topic_title: str = Field(description="The title of the topic.")
    part: InterviewPart = Field(description="The part of the interview the topic belongs to.")
    position: int = Field(description="The rank of the topic in its part, at least 1.")
    total: int = Field(description="The number of topics of the part, at least 1.")
    text: str = Field(description="The text of the question.")
    options: List[QuestionOption] = Field(default=[], description="The options, none for a free answer only.")
    harness_key: Optional[str] = Field(default=None, description="The key of harness.yaml the answer fills, if any.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewQuestionInvalidId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewQuestionInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("topic_id", mode="before")
    def validate_topic_id(cls, value: JsonValue) -> str:
        """Check that ``topic_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewQuestionInvalidTopicId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewQuestionInvalidTopicId(f"Invalid topic_id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("topic_title", mode="before")
    def validate_topic_title(cls, value: JsonValue) -> str:
        """Check that ``topic_title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewQuestionInvalidTopicTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewQuestionInvalidTopicTitle(
                f"Invalid topic_title: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("part", mode="before")
    def validate_part(cls, value: JsonValue) -> InterviewPart:
        """Check that ``part`` is an InterviewPart or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InterviewPart: The member.

        Raises:
            SEInterviewQuestionInvalidPart: If the value is no InterviewPart.
        """
        if isinstance(value, InterviewPart):
            return value
        allowed = [member.value for member in InterviewPart]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return InterviewPart(text)
        raise SEInterviewQuestionInvalidPart(f"Invalid part: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("position", mode="before")
    def validate_position(cls, value: JsonValue) -> int:
        """Check that ``position`` is an integer of at least 1.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The position.

        Raises:
            SEInterviewQuestionInvalidPosition: If the value is a bool, no integer or below 1.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEInterviewQuestionInvalidPosition(
                f"Invalid position: {value!r}.", "Must be an integer of at least 1."
            )
        return value

    @field_validator("total", mode="before")
    def validate_total(cls, value: JsonValue) -> int:
        """Check that ``total`` is an integer of at least 1.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The total.

        Raises:
            SEInterviewQuestionInvalidTotal: If the value is a bool, no integer or below 1.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEInterviewQuestionInvalidTotal(f"Invalid total: {value!r}.", "Must be an integer of at least 1.")
        return value

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewQuestionInvalidText: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewQuestionInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check that ``options`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEInterviewQuestionInvalidOptions: If the value is no list or an option takes the free id.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEInterviewQuestionInvalidOptions(f"Invalid options: {value!r}.", "Must be a list of options.")
        for item in value:
            item_id = item.get("id") if isinstance(item, dict) else getattr(item, "id", None)
            if isinstance(item_id, str) and item_id.strip() == QuestionOption.FREE_ID:
                raise SEInterviewQuestionInvalidOptions(
                    f"Invalid options[].id: {item_id!r}.", f"Must not be {QuestionOption.FREE_ID!r}, the free answer."
                )
        return value

    @field_validator("harness_key", mode="before")
    def validate_harness_key(cls, value: JsonValue) -> Optional[str]:
        """Check that ``harness_key`` is a string with no whitespace, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped key, or ``None``.

        Raises:
            SEInterviewQuestionInvalidHarnessKey: If the value is no string, is empty or holds whitespace.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.split()) != 1:
            raise SEInterviewQuestionInvalidHarnessKey(
                f"Invalid harness_key: {value!r}.", "Must be a non-empty string with no whitespace."
            )
        return text

    @model_validator(mode="after")
    def validate_question(self) -> InterviewQuestion:  # noqa: N804
        """Check the id, the position and the options across fields.

        Returns:
            InterviewQuestion: The question, unchanged.

        Raises:
            SEInterviewQuestionInvalidId: If ``id`` does not start with the topic id and a dot.
            SEInterviewQuestionInvalidPosition: If ``position`` is above ``total``.
            SEInterviewQuestionOptionCount: If the options are neither none nor two to four.
            SEInterviewQuestionDuplicateOption: If two options share one id.
            SEInterviewQuestionOptionOrder: If the proposals have several sources, or the recommended or proposed
                options are repeated or misplaced.
        """
        if not self.id.startswith(f"{self.topic_id}."):
            raise SEInterviewQuestionInvalidId(f"Invalid id: {self.id!r}.", f"Must start with {self.topic_id + '.'!r}.")
        if self.position > self.total:
            raise SEInterviewQuestionInvalidPosition(
                f"Invalid position: {self.position!r}.", f"Must not exceed the total, {self.total}."
            )
        count = len(self.options)
        if count and not self.OPTIONS_MIN <= count <= self.OPTIONS_MAX:
            raise SEInterviewQuestionOptionCount(
                f"Invalid options: {count} given.",
                f"Must be none, or from {self.OPTIONS_MIN} to {self.OPTIONS_MAX}.",
            )
        ids = [option.id for option in self.options]
        if len(set(ids)) != len(ids):
            raise SEInterviewQuestionDuplicateOption(
                "Invalid options[].id: an id is listed twice.", "Must list each option once."
            )
        proposed = [index for index, option in enumerate(self.options) if option.is_proposed]
        recommended = [index for index, option in enumerate(self.options) if option.recommended]
        sources = {option.proposed_from for option in self.options if option.is_proposed}
        if len(sources) > 1 or len(recommended) > 1:
            raise SEInterviewQuestionOptionOrder(
                "Invalid options: several sources propose them, or several are recommended.",
                "Must have one source of proposals and at most one recommended option.",
            )
        first = proposed or recommended
        if first and (first[0] != 0 or (proposed and proposed != list(range(len(proposed))))):
            raise SEInterviewQuestionOptionOrder(
                "Invalid options: the proposed or recommended option is not first.",
                "Must put the proposal first, else the recommended option.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def recommended(self) -> Optional[QuestionOption]:
        """Give the recommended option.

        Returns:
            Optional[QuestionOption]: The recommended option, or ``None``.
        """
        return next((option for option in self.options if option.recommended), None)

    @property
    def proposal(self) -> Optional[QuestionOption]:
        """Give the proposed option.

        Returns:
            Optional[QuestionOption]: The proposed option, or ``None``.
        """
        return next((option for option in self.options if option.is_proposed), None)
