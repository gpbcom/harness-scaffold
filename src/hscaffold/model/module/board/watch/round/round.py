from __future__ import annotations

# Standard library imports
from re import ASCII, fullmatch
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.round.exception import (
    SEFixRoundInvalidComments,
    SEFixRoundInvalidGate,
    SEFixRoundInvalidId,
    SEFixRoundInvalidQaRun,
    SEFixRoundInvalidReason,
)


class FixRound(BaseModel):
    """One round of fixes on a watched pull request (E-F6-04).

    Attributes:
        ID_PATTERN (ClassVar[str]): The shape of a round id.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        id (str): The id of the round.
        comments (List[str]): The ids of the comments it fixes.
        gate (RoundGate): Where the round stands.
        reason (Optional[str]): Why it stands there.
        qa_run (Optional[str]): The run of the QA fleet.
    """

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d+-r\d+$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    id: str = Field(description="The id of the round.")
    comments: List[str] = Field(description="The ids of the comments it fixes.")
    gate: RoundGate = Field(description="Where the round stands.")
    reason: Optional[str] = Field(default=None, description="Why it stands there.")
    qa_run: Optional[str] = Field(default=None, alias="qa-run", description="The run of the QA fleet.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches ``ID_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFixRoundInvalidId: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.ID_PATTERN, text, ASCII):
            raise SEFixRoundInvalidId(
                f"Invalid id: {value!r}.", "Must be a ticket ID, then -r and the number of the round."
            )
        return text

    @field_validator("comments", mode="before")
    def validate_comments(cls, value: JsonValue) -> List[str]:
        """Check that ``comments`` is a non-empty list of distinct comment ids and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids.

        Raises:
            SEFixRoundInvalidComments: If the value is refused.
        """
        must = "Must be a non-empty list of distinct comment ids."
        if not isinstance(value, (list, tuple)) or not value:
            raise SEFixRoundInvalidComments(f"Invalid comments: {value!r}.", must)
        ids = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if len(ids) != len(value) or len(set(ids)) != len(ids):
            raise SEFixRoundInvalidComments(f"Invalid comments: {value!r}.", must)
        return ids

    @field_validator("gate", mode="before")
    def validate_gate(cls, value: JsonValue) -> RoundGate:
        """Check that ``gate`` is a ``RoundGate`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RoundGate: The member.

        Raises:
            SEFixRoundInvalidGate: If the value is refused.
        """
        allowed = [member.value for member in RoundGate]
        if isinstance(value, str) and value in allowed:
            return RoundGate(value)
        raise SEFixRoundInvalidGate(f"Invalid gate: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFixRoundInvalidReason: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEFixRoundInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("qa_run", mode="before")
    def validate_qa_run(cls, value: JsonValue) -> Optional[str]:
        """Check that ``qa_run`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFixRoundInvalidQaRun: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEFixRoundInvalidQaRun(f"Invalid qa_run: {value!r}.", "Must be a non-empty string.")
        return text
