from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.filed.exception import (
    SEFiledCustomerIssueBoardMismatch,
    SEFiledCustomerIssueInvalidBoardProblem,
    SEFiledCustomerIssueInvalidFlag,
    SEFiledCustomerIssueInvalidLabels,
)


class FiledCustomerIssue(BaseModel):
    """A customer issue filed on the Git host, and where it stands on the board.

    Attributes:
        issue (GitIssue): The issue created on the host.
        kind (CustomerIssueKind): The kind of the issue.
        labels (List[str]): The labels put on the issue.
        awaiting_approval (bool): Whether the issue awaits a maintainer's approval.
        on_board (bool): Whether the issue is an item of the board.
        board_problem (Optional[str]): Why the issue is not on the board, if it is not.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    issue: GitIssue = Field(description="The issue created on the host.")
    kind: CustomerIssueKind = Field(description="The kind of the issue.")
    labels: List[str] = Field(description="The labels put on the issue.")
    awaiting_approval: bool = Field(description="Whether the issue awaits a maintainer's approval.")
    on_board: bool = Field(description="Whether the issue is an item of the board.")
    board_problem: Optional[str] = Field(default=None, description="Why the issue is not on the board, if it is not.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> List[str]:
        """Check that the labels are a non-empty list of distinct non-empty strings.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            List[str]: The stripped labels.

        Raises:
            SEFiledCustomerIssueInvalidLabels: If the value is not such a list.
        """
        if (
            not isinstance(value, list)
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEFiledCustomerIssueInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        labels = [str(item).strip() for item in value]
        if len(set(labels)) != len(labels):
            raise SEFiledCustomerIssueInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must hold no duplicate.",
            )
        return labels

    @field_validator("awaiting_approval", "on_board", mode="before")
    def validate_flag(cls, value: JsonValue) -> bool:
        """Check that a flag is a real boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SEFiledCustomerIssueInvalidFlag: If the value is not a boolean.
        """
        if not isinstance(value, bool):
            raise SEFiledCustomerIssueInvalidFlag(
                f"Invalid flag: {value!r}.",
                "Must be true or false.",
            )
        return value

    @field_validator("board_problem", mode="before")
    def validate_board_problem(cls, value: JsonValue) -> Optional[str]:
        """Check that the board problem is a non-empty string when given.

        Args:
            value (JsonValue): The raw board problem.

        Returns:
            Optional[str]: The stripped board problem, or ``None``.

        Raises:
            SEFiledCustomerIssueInvalidBoardProblem: If the value is neither None nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFiledCustomerIssueInvalidBoardProblem(
                f"Invalid board_problem: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_board(self) -> FiledCustomerIssue:  # noqa: N804
        """Check that an issue on the board carries no board problem.

        Returns:
            FiledCustomerIssue: The filed issue itself.

        Raises:
            SEFiledCustomerIssueBoardMismatch: If ``on_board`` is true and ``board_problem`` is set.
        """
        if self.on_board and self.board_problem is not None:
            raise SEFiledCustomerIssueBoardMismatch(
                f"Invalid board_problem: {self.board_problem!r}.",
                "Must be unset when the issue is on the board.",
            )
        return self
