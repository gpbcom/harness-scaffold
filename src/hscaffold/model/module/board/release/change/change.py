from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.release.change.exception import (
    SEReleaseChangeInvalidBranch,
    SEReleaseChangeInvalidKind,
    SEReleaseChangeInvalidNumber,
    SEReleaseChangeInvalidTitle,
)
from hscaffold.model.module.board.release.enums import ChangeKind


class ReleaseChange(BaseModel):
    """One change a release carries (E-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        number (Optional[int]): The pull request number, at least 1, if any.
        title (str): The title of the change.
        branch (Optional[str]): The branch of the change, if any.
        kind (ChangeKind): The kind of the change.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    REQUIRED: ClassVar[List[str]] = ["title"]

    number: Optional[int] = Field(default=None, description="The pull request number, at least 1, if any.")
    title: str = Field(description="The title of the change.")
    branch: Optional[str] = Field(default=None, description="The branch of the change, if any.")
    kind: ChangeKind = Field(default=ChangeKind.OTHER, description="The kind of the change.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        return {**{name: None for name in cls.REQUIRED}, **data}

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> Optional[int]:
        """Check that ``number`` is an integer of at least 1, ``None`` giving ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The number, or ``None``.

        Raises:
            SEReleaseChangeInvalidNumber: If the value is a bool, no integer, or below 1.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEReleaseChangeInvalidNumber(f"Invalid number: {value!r}.", "Must be an integer of at least 1.")
        return value

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEReleaseChangeInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseChangeInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue) -> Optional[str]:
        """Check that ``branch`` is a string, strip it, and turn an empty one into ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped branch, or ``None``.

        Raises:
            SEReleaseChangeInvalidBranch: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEReleaseChangeInvalidBranch(f"Invalid branch: {value!r}.", "Must be a string.")
        return value.strip() or None

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ChangeKind:
        """Check that ``kind`` is a ``ChangeKind`` or its exact value, ``None`` giving ``OTHER``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ChangeKind: The kind.

        Raises:
            SEReleaseChangeInvalidKind: If the value is neither a ``ChangeKind`` nor one of its values.
        """
        if value is None:
            return ChangeKind.OTHER
        if isinstance(value, ChangeKind):
            return value
        if isinstance(value, str) and value in {member.value for member in ChangeKind}:
            return ChangeKind(value)
        raise SEReleaseChangeInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ChangeKind)}.",
        )
