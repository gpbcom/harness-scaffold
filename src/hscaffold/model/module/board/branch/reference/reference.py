from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.branch.reference.exception import (
    SEBranchReferenceInvalidCommit,
    SEBranchReferenceInvalidName,
)


class BranchReference(BaseModel):
    """One local or remote-tracking branch and its commit.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        COMMIT_PATTERN (ClassVar[str]): The shape of a full SHA-1 or SHA-256 hash.
        name (str): The branch name, without its reference prefix.
        commit (str): The full hash of its commit.

    Notes:
        - **The name is not judged**: a name the verdict refuses is read too, so that the survey can report it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"

    name: str = Field(description="The branch name, without its reference prefix.")
    commit: str = Field(description="The full hash of its commit.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string, kept as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The name, unchanged.

        Raises:
            SEBranchReferenceInvalidName: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value:
            raise SEBranchReferenceInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value

    @field_validator("commit", mode="before")
    def validate_commit(cls, value: JsonValue) -> str:
        """Check that ``commit`` is a full hash.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The hash.

        Raises:
            SEBranchReferenceInvalidCommit: If the value is no string or does not match ``COMMIT_PATTERN``.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.COMMIT_PATTERN, value):
            raise SEBranchReferenceInvalidCommit(
                f"Invalid commit: {value!r}.", "Must be a hash of 40 or 64 lowercase hexadecimal characters."
            )
        return value
