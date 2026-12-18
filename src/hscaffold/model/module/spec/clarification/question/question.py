from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Dict, Optional, Tuple, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationMode
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.question.exception import (
    SEClarificationQuestionAnswerIncomplete,
    SEClarificationQuestionInvalidAnswer,
    SEClarificationQuestionInvalidAnsweredAt,
    SEClarificationQuestionInvalidApplied,
    SEClarificationQuestionInvalidId,
    SEClarificationQuestionInvalidMode,
    SEClarificationQuestionInvalidTextDigest,
)


class ClarificationQuestion(ClarificationFinding):
    """A finding put to the person, with its mode and, once given, its answer.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of a question id.
        DIGEST_PATTERN (ClassVar[str]): The pattern of the digest of the line concerned.
        id (str): The id of the question.
        mode (ClarificationMode): Whether the question is asked or only warned about.
        text_digest (str): The digest of the line concerned.
        answer (Optional[Union[int, ClarificationAnswer]]): The number of an option, ``keep`` or ``skip``.
        answered_at (Optional[datetime]): When the answer was given, in UTC.
        applied (bool): Whether the edit of the chosen option was applied.
    """

    ID_PATTERN: ClassVar[str] = r"Q-\d{3,}"
    DIGEST_PATTERN: ClassVar[str] = r"sha256:[0-9a-f]{64}"

    id: str = Field(description="The id of the question.")
    mode: ClarificationMode = Field(description="Whether the question is asked or only warned about.")
    text_digest: str = Field(description="The digest of the line concerned.")
    answer: Optional[Union[int, ClarificationAnswer]] = Field(
        default=None, description="The number of an option from 1, keep or skip."
    )
    answered_at: Optional[datetime] = Field(default=None, description="When the answer was given, in UTC.")
    applied: bool = Field(default=False, description="Whether the edit of the chosen option was applied.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _revalidated(self, changes: Dict[str, JsonValue]) -> ClarificationQuestion:
        """Build a validated question from this one with some keys changed.

        Args:
            changes (Dict[str, JsonValue]): The keys to change, by alias.

        Returns:
            ClarificationQuestion: The new question.
        """
        data: Dict[str, JsonValue] = self.model_dump(mode="json", by_alias=True)
        data.update(changes)
        return ClarificationQuestion.model_validate(data)

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches ``ID_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEClarificationQuestionInvalidId: If the value is no string or breaks the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.ID_PATTERN, value.strip()):
            raise SEClarificationQuestionInvalidId(
                f"Invalid id: {value!r}.", "Must be Q- followed by at least three digits."
            )
        return value.strip()

    @field_validator("mode", mode="before")
    def validate_mode(cls, value: JsonValue) -> ClarificationMode:
        """Check that ``mode`` is a mode or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClarificationMode: The mode.

        Raises:
            SEClarificationQuestionInvalidMode: If the value is no mode.
        """
        if isinstance(value, ClarificationMode):
            return value
        allowed = [mode.value for mode in ClarificationMode]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return ClarificationMode(text)
        raise SEClarificationQuestionInvalidMode(f"Invalid mode: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("text_digest", mode="before")
    def validate_text_digest(cls, value: JsonValue) -> str:
        """Check that ``text_digest`` matches ``DIGEST_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEClarificationQuestionInvalidTextDigest: If the value is no string or breaks the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.DIGEST_PATTERN, value.strip()):
            raise SEClarificationQuestionInvalidTextDigest(
                f"Invalid text_digest: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal characters."
            )
        return value.strip()

    @field_validator("answer", mode="before")
    def validate_answer(cls, value: JsonValue) -> Optional[Union[int, ClarificationAnswer]]:
        """Check that ``answer`` is absent, a number from 1, ``keep`` or ``skip``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Union[int, ClarificationAnswer]]: The answer, or ``None``.

        Raises:
            SEClarificationQuestionInvalidAnswer: If the value is a bool, a number below 1 or an unknown text.
        """
        if value is None:
            return None
        if isinstance(value, ClarificationAnswer):
            return value
        if isinstance(value, int) and not isinstance(value, bool) and value >= ClarificationFinding.RECOMMENDED:
            return value
        allowed = [answer.value for answer in ClarificationAnswer]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return ClarificationAnswer(text)
        raise SEClarificationQuestionInvalidAnswer(
            f"Invalid answer: {value!r}.", f"Must be the number of an option or one of {', '.join(allowed)}."
        )

    @field_validator("answered_at", mode="before")
    def validate_answered_at(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the time is absent or timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            Optional[datetime]: The time converted to UTC, or ``None``.

        Raises:
            SEClarificationQuestionInvalidAnsweredAt: If the value is not a timezone-aware time.
        """
        if value is None:
            return None
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEClarificationQuestionInvalidAnsweredAt(
                    f"Invalid answered_at: {value!r}.",
                    "Must be an ISO 8601 date and time with an offset.",
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEClarificationQuestionInvalidAnsweredAt(
                f"Invalid answered_at: {value!r}.",
                "Must be an ISO 8601 date and time with an offset.",
            )
        return parsed.astimezone(UTC)

    @field_validator("applied", mode="before")
    def validate_applied(cls, value: JsonValue) -> bool:
        """Check that ``applied`` is a bool, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEClarificationQuestionInvalidApplied: If the value is neither ``None`` nor a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEClarificationQuestionInvalidApplied(f"Invalid applied: {value!r}.", "Must be true or false.")
        return value

    @model_validator(mode="after")
    def validate_answer_rules(self) -> ClarificationQuestion:  # noqa: N804
        """Check that the answer is complete, within the options, and that only a number is applied.

        Returns:
            ClarificationQuestion: The question.

        Raises:
            SEClarificationQuestionAnswerIncomplete: If only one of ``answer`` and ``answered_at`` is given.
            SEClarificationQuestionInvalidAnswer: If the number is beyond the options.
            SEClarificationQuestionInvalidApplied: If ``applied`` is true without a number as answer.
        """
        if (self.answer is None) != (self.answered_at is None):
            raise SEClarificationQuestionAnswerIncomplete(
                "Invalid question: answer and answered_at are not given together.",
                "Must give both or neither.",
            )
        if isinstance(self.answer, int) and not isinstance(self.answer, ClarificationAnswer):
            if self.answer > len(self.options):
                raise SEClarificationQuestionInvalidAnswer(
                    f"Invalid answer: {self.answer!r}.", f"Must be at most {len(self.options)}, the number of options."
                )
        elif self.applied:
            raise SEClarificationQuestionInvalidApplied(
                "Invalid applied: true.", "Must come with the number of an option as answer."
            )
        return self

    @property
    def is_closed(self) -> bool:
        """Whether nothing is left to do for this question.

        Returns:
            bool: ``True`` when kept, applied, or answered by an option that changes nothing.
        """
        if self.answer == ClarificationAnswer.KEEP or self.applied:
            return True
        if isinstance(self.answer, int) and not isinstance(self.answer, ClarificationAnswer):
            option = self.options[self.answer - 1]
            return option.edit is None and not option.free
        return False

    @property
    def key(self) -> Tuple[str, str, str, str]:
        """What makes two questions the same finding on the same text, the line number left out.

        Returns:
            Tuple[str, str, str, str]: The check, the page, the finding and the digest of the text.
        """
        return (self.check.value, self.page, self.finding, self.text_digest)

    def answered(
        self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False
    ) -> ClarificationQuestion:
        """Give a new validated question holding an answer.

        Args:
            answer (Union[int, ClarificationAnswer]): The number of an option, ``keep`` or ``skip``.
            answered_at (datetime): When the answer was given.
            applied (bool): Whether the edit of the chosen option was applied.

        Returns:
            ClarificationQuestion: The new question.
        """
        return self._revalidated(
            {
                "answer": answer.value if isinstance(answer, ClarificationAnswer) else answer,
                "answered-at": answered_at.isoformat(),
                "applied": applied,
            }
        )

    def warned(self) -> ClarificationQuestion:
        """Give a new question whose mode is ``WARNING``.

        Returns:
            ClarificationQuestion: The new question.
        """
        return self._revalidated({"mode": ClarificationMode.WARNING.value})
