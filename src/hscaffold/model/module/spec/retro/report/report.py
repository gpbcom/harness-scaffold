from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.retro.note.note import RetroNote
from hscaffold.model.module.spec.retro.report.enums import RetroRole
from hscaffold.model.module.spec.retro.report.exception import (
    SERetroReportInvalidNotes,
    SERetroReportInvalidOwner,
    SERetroReportInvalidRole,
)


class RetroReport(BaseModel):
    """What one retro-spec agent reports about an owner.

    Attributes:
        OWNER_PATTERN (ClassVar[str]): The pattern of an owner: ``F<n>``, ``T<nn>`` or a lower-case word.
        owner (str): The capability that owns the pages, or ``unowned``.
        role (RetroRole): The role of the agent.
        probable_bugs (Optional[List[RetroNote]]): The probable bugs, ``None`` when not reported.
        unsourced_facts (Optional[List[RetroNote]]): The facts no specification states, ``None`` when not reported.
        open_questions (Optional[List[RetroNote]]): The open questions, ``None`` when not reported.
        remaining (Optional[List[RetroNote]]): What remains to do, ``None`` when not reported.
        harness_problems (Optional[List[RetroNote]]): The problems of the harness, ``None`` when not reported.
    """

    OWNER_PATTERN: ClassVar[str] = r"^([a-z][a-z0-9-]*|F\d+|T\d+)$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    owner: str = Field(description="The capability that owns the pages, or unowned.")
    role: RetroRole = Field(description="The role of the agent.")
    probable_bugs: Optional[List[RetroNote]] = Field(
        default=None, alias="probable-bugs", description="The probable bugs, None when not reported."
    )
    unsourced_facts: Optional[List[RetroNote]] = Field(
        default=None, alias="unsourced-facts", description="The facts no specification states."
    )
    open_questions: Optional[List[RetroNote]] = Field(
        default=None, alias="open-questions", description="The open questions."
    )
    remaining: Optional[List[RetroNote]] = Field(default=None, description="What remains to do.")
    harness_problems: Optional[List[RetroNote]] = Field(
        default=None, alias="harness-problems", description="The problems of the harness."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is ``F<n>``, ``T<nn>`` or a lower-case word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped owner.

        Raises:
            SERetroReportInvalidOwner: If the value matches none of the forms.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.OWNER_PATTERN, text):
            raise SERetroReportInvalidOwner(
                f"Invalid owner: {value!r}.", "Must be F<n>, T<nn> or a lower-case word such as unowned."
            )
        return text

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> RetroRole:
        """Check that ``role`` is a role or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RetroRole: The role.

        Raises:
            SERetroReportInvalidRole: If the value is no role.
        """
        if isinstance(value, RetroRole):
            return value
        allowed = [role.value for role in RetroRole]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return RetroRole(text)
        raise SERetroReportInvalidRole(f"Invalid role: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator(
        "probable_bugs", "unsourced_facts", "open_questions", "remaining", "harness_problems", mode="before"
    )
    def validate_notes(cls, value: JsonValue) -> Optional[JsonValue]:
        """Check that a list of notes is absent or a list of notes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[JsonValue]: The list, or ``None`` when not reported.

        Raises:
            SERetroReportInvalidNotes: If the value is no list, or holds anything but notes.
        """
        if value is None:
            return None
        if not isinstance(value, list) or not all(isinstance(item, (dict, RetroNote)) for item in value):
            raise SERetroReportInvalidNotes(f"Invalid notes: {value!r}.", "Must be a list of notes.")
        return value
