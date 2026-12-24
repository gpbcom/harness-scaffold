from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.exception import (
    SEBoardLinkCellMismatch,
    SEBoardLinkInvalidBranch,
    SEBoardLinkInvalidCell,
    SEBoardLinkInvalidChecksFailed,
    SEBoardLinkInvalidPullRequest,
    SEBoardLinkInvalidWorktree,
)


class BoardLink(BaseModel):
    """The worktree and pull request of one ticket (UC-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        CHECKS_FAILED_MIN (ClassVar[int]): The lowest number of failed checks.
        PULL_REQUEST_MIN (ClassVar[int]): The lowest pull request number.
        worktree (Optional[str]): The worktree folder, relative to the project root, written with ``/``.
        branch (Optional[str]): The branch of the ticket.
        pull_request (Optional[int]): The number of the pull request.
        cell (PullRequestCell): What the pull request cell shows.
        checks_failed (int): The number of failed checks.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    CHECKS_FAILED_MIN: ClassVar[int] = 0
    PULL_REQUEST_MIN: ClassVar[int] = 1

    worktree: Optional[str] = Field(default=None, description="The worktree folder, relative to the project root.")
    branch: Optional[str] = Field(default=None, description="The branch of the ticket.")
    pull_request: Optional[int] = Field(default=None, description="The number of the pull request.")
    cell: PullRequestCell = Field(default=PullRequestCell.NONE, description="What the pull request cell shows.")
    checks_failed: int = Field(default=0, description="The number of failed checks.")

    @field_validator("worktree", mode="before")
    def validate_worktree(cls, value: JsonValue) -> Optional[str]:
        """Check that ``worktree`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBoardLinkInvalidWorktree: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardLinkInvalidWorktree(f"Invalid worktree: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: JsonValue) -> Optional[str]:
        """Check that ``branch`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBoardLinkInvalidBranch: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardLinkInvalidBranch(f"Invalid branch: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("pull_request", mode="before")
    def validate_pull_request(cls, value: JsonValue) -> Optional[int]:
        """Check that ``pull_request`` is a whole number of at least ``PULL_REQUEST_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The number, or the default.

        Raises:
            SEBoardLinkInvalidPullRequest: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.PULL_REQUEST_MIN:
            raise SEBoardLinkInvalidPullRequest(
                f"Invalid pull_request: {value!r}.", f"Must be an integer of at least {cls.PULL_REQUEST_MIN}."
            )
        return value

    @field_validator("cell", mode="before")
    def validate_cell(cls, value: JsonValue) -> PullRequestCell:
        """Check that ``cell`` is a ``PullRequestCell`` or its exact value, and give ``None`` the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PullRequestCell: The member.

        Raises:
            SEBoardLinkInvalidCell: If the value is neither a ``PullRequestCell`` nor one of its values.
        """
        if value is None:
            return PullRequestCell.NONE
        if isinstance(value, PullRequestCell):
            return value
        if isinstance(value, str) and value in {member.value for member in PullRequestCell}:
            return PullRequestCell(value)
        raise SEBoardLinkInvalidCell(
            f"Invalid cell: {value!r}.", f"Must be one of: {', '.join(member.value for member in PullRequestCell)}."
        )

    @field_validator("checks_failed", mode="before")
    def validate_checks_failed(cls, value: JsonValue) -> int:
        """Check that ``checks_failed`` is a whole number of at least ``CHECKS_FAILED_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, or the default.

        Raises:
            SEBoardLinkInvalidChecksFailed: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CHECKS_FAILED_MIN:
            raise SEBoardLinkInvalidChecksFailed(
                f"Invalid checks_failed: {value!r}.", f"Must be an integer of at least {cls.CHECKS_FAILED_MIN}."
            )
        return value

    @model_validator(mode="after")
    def validate_cell_matches(self) -> BoardLink:  # noqa: N804
        """Check that the cell agrees with the pull request and the branch.

        Returns:
            BoardLink: The model.

        Raises:
            SEBoardLinkCellMismatch: If a found cell has no pull request, another cell has one, or a plain-git cell
                has no branch.
        """
        if (self.cell == PullRequestCell.FOUND) != (self.pull_request is not None):
            raise SEBoardLinkCellMismatch(
                f"Invalid cell: {self.cell.value!r}.", "Must be found exactly when there is a pull request."
            )
        if self.cell == PullRequestCell.PLAIN_GIT and self.branch is None:
            raise SEBoardLinkCellMismatch(f"Invalid cell: {self.cell.value!r}.", "Must come with a branch.")
        return self
