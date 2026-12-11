from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.git_adapters.branches.exceptions import (
    SEGitBranchInvalidCommit,
    SEGitBranchInvalidName,
)


class GitBranch(BaseModel):
    """A branch with its last commit.

    Attributes:
        name (str): The name of the branch.
        commit (Optional[str]): The last commit of the branch.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the branch.")
    commit: Optional[str] = Field(default=None, description="The last commit of the branch.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEGitBranchInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitBranchInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("commit", mode="before")
    def validate_commit(cls, value: JsonValue) -> Optional[str]:
        """Check that the commit is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw commit.

        Returns:
            Optional[str]: The stripped commit, or ``None``.

        Raises:
            SEGitBranchInvalidCommit: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitBranchInvalidCommit(
                f"Invalid commit: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()
