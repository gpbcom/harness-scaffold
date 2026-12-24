from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause
from hscaffold.model.module.adoption.screen.draft.finding.exception import (
    SEDraftFindingInvalidCause,
    SEDraftFindingInvalidLine,
    SEDraftFindingInvalidStatement,
)


class DraftFinding(BaseModel):
    """One statement of a drawn screen specification that cannot be accepted as it is.

    Attributes:
        LINE_MIN (int): The smallest line number.
        line (int): The line of the statement in the draft.
        statement (str): The text of the statement.
        cause (DraftCause): Why it is a finding.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    LINE_MIN: ClassVar[int] = 1

    line: int = Field(description="The line of the statement in the draft.")
    statement: str = Field(description="The text of the statement.")
    cause: DraftCause = Field(description="Why it is a finding.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SEDraftFindingInvalidLine: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEDraftFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDraftFindingInvalidStatement: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDraftFindingInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("cause", mode="before")
    def validate_cause(cls, value: JsonValue) -> DraftCause:
        """Check that ``cause`` is a DraftCause or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DraftCause: The cause.

        Raises:
            SEDraftFindingInvalidCause: If the value is not a DraftCause.
        """
        if isinstance(value, DraftCause):
            return value
        allowed = [member.value for member in DraftCause]
        if isinstance(value, str) and value.strip() in allowed:
            return DraftCause(value.strip())
        raise SEDraftFindingInvalidCause(f"Invalid cause: {value!r}.", f"Must be one of {', '.join(allowed)}.")
