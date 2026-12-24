from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.branch.worktree.exception import (
    SEBranchWorktreeInvalidBranch,
    SEBranchWorktreeInvalidPath,
)


class BranchWorktree(BaseModel):
    """One branch checked out in a linked worktree.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        branch (str): The branch the worktree holds.
        path (Path): The absolute folder of the worktree.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    branch: str = Field(description="The branch the worktree holds.")
    path: Path = Field(description="The absolute folder of the worktree.")

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue) -> str:
        """Check that ``branch`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped branch name.

        Raises:
            SEBranchWorktreeInvalidBranch: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBranchWorktreeInvalidBranch(f"Invalid branch: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is an absolute path, a string being stripped first.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The path as text for Pydantic to turn into a ``Path``.

        Raises:
            SEBranchWorktreeInvalidPath: If the value is neither a path nor a string, or is not absolute.
        """
        if isinstance(value, str):
            path = Path(value.strip())
        elif isinstance(value, Path):
            path = value
        else:
            path = Path()
        if not path.is_absolute():
            raise SEBranchWorktreeInvalidPath(f"Invalid path: {value!r}.", "Must be an absolute path.")
        return str(path)
