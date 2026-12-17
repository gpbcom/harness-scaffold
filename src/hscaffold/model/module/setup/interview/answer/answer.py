from __future__ import annotations

# Standard library imports
import re
from datetime import date, datetime
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.answer.exception import (
    SEInterviewAnswerInvalidAnswer,
    SEInterviewAnswerInvalidGivenBy,
    SEInterviewAnswerInvalidHarnessKey,
    SEInterviewAnswerInvalidHistory,
    SEInterviewAnswerInvalidId,
    SEInterviewAnswerInvalidOn,
    SEInterviewAnswerInvalidOption,
    SEInterviewAnswerInvalidProposedBy,
    SEInterviewAnswerInvalidQuestion,
    SEInterviewAnswerInvalidReason,
    SEInterviewAnswerInvalidSource,
    SEInterviewAnswerInvalidState,
    SEInterviewAnswerNoAuthor,
    SEInterviewAnswerNoReason,
    SEInterviewAnswerNoSource,
    SEInterviewAnswerNoText,
)


class InterviewAnswer(BaseModel):
    """One answer, or one open question, of an interview topic.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The answer's id, ``<topic id>.<n>``, where n is a positive integer.
        question (str): The question asked.
        answer (Optional[str]): The answer's text.
        option (Optional[str]): The id of the option chosen, or ``free``.
        state (AnswerState): The state of the answer.
        given_by (Optional[str]): The person who answered.
        proposed_by (Optional[str]): Who proposed the answer: ``agent``, ``scan`` or a pack id.
        source (Optional[str]): The file the proposal comes from, optionally followed by ``:<line>``.
        on (date): The date of the answer.
        harness_key (Optional[str]): The key of ``harness.yaml`` the answer fills, with no whitespace.
        reason (Optional[str]): Why the question is open or not applicable.
        history (List[InterviewAnswer]): The earlier answers of this question, oldest first.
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

    id: str = Field(description="The answer's id, <topic id>.<n>, where n is a positive integer.")
    question: str = Field(description="The question asked.")
    answer: Optional[str] = Field(default=None, description="The answer's text.")
    option: Optional[str] = Field(default=None, description="The id of the option chosen, or free.")
    state: AnswerState = Field(description="The state of the answer.")
    given_by: Optional[str] = Field(default=None, description="The person who answered.")
    proposed_by: Optional[str] = Field(default=None, description="Who proposed the answer: agent, scan or a pack id.")
    source: Optional[str] = Field(default=None, description="The file the proposal comes from, then :<line>.")
    on: date = Field(description="The date of the answer.")
    harness_key: Optional[str] = Field(default=None, description="The key of harness.yaml the answer fills.")
    reason: Optional[str] = Field(default=None, description="Why the question is open or not applicable.")
    history: List[InterviewAnswer] = Field(
        default=[], description="The earlier answers of this question, oldest first."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is ``<topic id>.<n>`` with a positive n and no whitespace, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEInterviewAnswerInvalidId: If the value is no string or has not that shape.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(r"\S+\.[1-9][0-9]*", text):
            raise SEInterviewAnswerInvalidId(
                f"Invalid id: {value!r}.", "Must be a topic id, a dot and a positive integer, with no whitespace."
            )
        return text

    @field_validator("question", mode="before")
    def validate_question(cls, value: JsonValue) -> str:
        """Check that ``question`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewAnswerInvalidQuestion: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidQuestion(f"Invalid question: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("answer", mode="before")
    def validate_answer(cls, value: JsonValue) -> Optional[str]:
        """Check that ``answer`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidAnswer: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidAnswer(f"Invalid answer: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("option", mode="before")
    def validate_option(cls, value: JsonValue) -> Optional[str]:
        """Check that ``option`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidOption: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidOption(f"Invalid option: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> AnswerState:
        """Check that ``state`` is a AnswerState or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AnswerState: The member.

        Raises:
            SEInterviewAnswerInvalidState: If the value is no AnswerState.
        """
        if isinstance(value, AnswerState):
            return value
        allowed = [member.value for member in AnswerState]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return AnswerState(text)
        raise SEInterviewAnswerInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("given_by", mode="before")
    def validate_given_by(cls, value: JsonValue) -> Optional[str]:
        """Check that ``given_by`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidGivenBy: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidGivenBy(
                f"Invalid given_by: {value!r}.", "Must be a non-empty string, or None."
            )
        return text

    @field_validator("proposed_by", mode="before")
    def validate_proposed_by(cls, value: JsonValue) -> Optional[str]:
        """Check that ``proposed_by`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidProposedBy: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidProposedBy(
                f"Invalid proposed_by: {value!r}.", "Must be a non-empty string, or None."
            )
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> Optional[str]:
        """Check that ``source`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidSource: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("on", mode="before")
    def validate_on(cls, value: JsonValue) -> date:
        """Check that ``on`` is a date or an ISO 8601 date string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            date: The date.

        Raises:
            SEInterviewAnswerInvalidOn: If the value is a datetime, no date or no ISO 8601 date string.
        """
        if isinstance(value, datetime):
            raise SEInterviewAnswerInvalidOn(f"Invalid on: {value!r}.", "Must be a date, not a datetime.")
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as error:
                raise SEInterviewAnswerInvalidOn(f"Invalid on: {value!r}.", "Must be an ISO 8601 date.") from error
        raise SEInterviewAnswerInvalidOn(f"Invalid on: {value!r}.", "Must be a date or an ISO 8601 date string.")

    @field_validator("harness_key", mode="before")
    def validate_harness_key(cls, value: JsonValue) -> Optional[str]:
        """Check that ``harness_key`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidHarnessKey: If the value is no string or is empty or holds whitespace.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text):
            raise SEInterviewAnswerInvalidHarnessKey(
                f"Invalid harness_key: {value!r}.", "Must be a non-empty string with no whitespace, or None."
            )
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewAnswerInvalidReason: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewAnswerInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("history", mode="before")
    def validate_history(cls, value: JsonValue) -> JsonValue:
        """Check that ``history`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEInterviewAnswerInvalidHistory: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEInterviewAnswerInvalidHistory(f"Invalid history: {value!r}.", "Must be a list of answers.")
        return value

    @model_validator(mode="after")
    def validate_history_entries(self) -> InterviewAnswer:  # noqa: N804
        """Check that every earlier answer is of this question and has no history of its own.

        Returns:
            InterviewAnswer: The answer, unchanged.

        Raises:
            SEInterviewAnswerInvalidHistory: If an entry has another ``id`` or a history of its own.
        """
        for entry in self.history:
            if entry.id != self.id or entry.history:
                raise SEInterviewAnswerInvalidHistory(
                    f"Invalid history: the entry {entry.id!r} does not belong to the answer {self.id!r}.",
                    "Must hold earlier answers of the same id, each with an empty history.",
                )
        return self

    @model_validator(mode="after")
    def validate_state_fields(self) -> InterviewAnswer:  # noqa: N804
        """Check that the state has the fields it needs.

        Returns:
            InterviewAnswer: The answer, unchanged.

        Raises:
            SEInterviewAnswerNoText: If an answered or proposed answer has no ``answer``.
            SEInterviewAnswerNoAuthor: If an answered answer has no ``given_by``.
            SEInterviewAnswerNoSource: If a proposed answer has no ``proposed_by``.
            SEInterviewAnswerNoReason: If an open or not-applicable answer has no ``reason``.
        """
        if self.state in (AnswerState.ANSWERED, AnswerState.PROPOSED) and self.answer is None:
            raise SEInterviewAnswerNoText(
                f"Invalid answer: None for the {self.state.value} answer {self.id!r}.", "Must be a text."
            )
        if self.state == AnswerState.ANSWERED and self.given_by is None:
            raise SEInterviewAnswerNoAuthor(
                f"Invalid given-by: None for the answer {self.id!r}.", "Must name the person who answered."
            )
        if self.state == AnswerState.PROPOSED and self.proposed_by is None:
            raise SEInterviewAnswerNoSource(
                f"Invalid proposed-by: None for the answer {self.id!r}.", "Must be agent, scan or a pack id."
            )
        if self.state in (AnswerState.OPEN, AnswerState.NOT_APPLICABLE) and self.reason is None:
            raise SEInterviewAnswerNoReason(
                f"Invalid reason: None for the {self.state.value} answer {self.id!r}.", "Must say why."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def topic_id(self) -> str:
        """Give the id of the topic the answer belongs to.

        Returns:
            str: The id before its last dot.
        """
        return self.id.rsplit(".", 1)[0]
