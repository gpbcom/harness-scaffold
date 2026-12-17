from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.exception import (
    SEBoardItemInvalidAssignee,
    SEBoardItemInvalidBlockedBy,
    SEBoardItemInvalidClosed,
    SEBoardItemInvalidColumn,
    SEBoardItemInvalidKind,
    SEBoardItemInvalidLabels,
    SEBoardItemInvalidMilestone,
    SEBoardItemInvalidParent,
    SEBoardItemInvalidPullRequest,
    SEBoardItemInvalidRoadmapId,
    SEBoardItemInvalidTitle,
    SEBoardItemInvalidToolId,
    SEBoardItemInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class BoardItem(PmModel):
    """One item of the board.

    Attributes:
        roadmap_id (str): The roadmap ID of the item.
        kind (BoardItemKind): The kind of the item.
        title (str): The title of the item.
        tool_id (Optional[str]): The tool's id of the item.
        url (Optional[str]): The URL of the item.
        parent (Optional[str]): The roadmap ID of the parent item.
        blocked_by (List[str]): The roadmap IDs that block the item.
        column (TicketState): The state whose mapped column holds the item.
        closed (bool): Whether the item is closed.
        assignee (Optional[ToolAccount]): The account the item is assigned to.
        milestone (Optional[str]): The milestone of the item.
        pull_request (Optional[str]): The pull request of the item.
        labels (List[str]): The labels of the item.
    """

    roadmap_id: str = Field(description="The roadmap ID of the item.")
    kind: BoardItemKind = Field(description="The kind of the item.")
    title: str = Field(description="The title of the item.")
    tool_id: Optional[str] = Field(default=None, description="The tool's id of the item.")
    url: Optional[str] = Field(default=None, description="The URL of the item.")
    parent: Optional[str] = Field(default=None, description="The roadmap ID of the parent item.")
    blocked_by: List[str] = Field(default_factory=list, description="The roadmap IDs that block the item.")
    column: Optional[TicketState] = Field(default=None, description="The state whose mapped column holds the item.")
    closed: bool = Field(default=False, description="Whether the item is closed.")
    assignee: Optional[ToolAccount] = Field(default=None, description="The account the item is assigned to.")
    milestone: Optional[str] = Field(default=None, description="The milestone of the item.")
    pull_request: Optional[str] = Field(default=None, description="The pull request of the item.")
    labels: List[str] = Field(default_factory=list, description="The labels of the item.")

    @field_validator("roadmap_id", mode="before")
    def validate_roadmap_id(cls, value: JsonValue) -> str:
        """Check that the roadmap id is a non-empty string.

        Args:
            value (JsonValue): The raw roadmap id.

        Returns:
            str: The stripped roadmap id.

        Raises:
            SEBoardItemInvalidRoadmapId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidRoadmapId(
                f"Invalid roadmap id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> BoardItemKind:
        """Check that the kind is a ``BoardItemKind`` or its string value, or absent.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            BoardItemKind: The kind.

        Raises:
            SEBoardItemInvalidKind: If the value is not a ``BoardItemKind``.
        """
        if isinstance(value, BoardItemKind):
            return value
        if isinstance(value, str) and value in {member.value for member in BoardItemKind}:
            return BoardItemKind(value)
        raise SEBoardItemInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(member.value for member in BoardItemKind)}.",
        )

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEBoardItemInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tool_id", mode="before")
    def validate_tool_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the tool id is absent or a non-empty string.

        Args:
            value (JsonValue): The raw tool id.

        Returns:
            Optional[str]: The stripped tool id, or ``None``.

        Raises:
            SEBoardItemInvalidToolId: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidToolId(
                f"Invalid tool id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that the url is absent or a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            Optional[str]: The stripped url, or ``None``.

        Raises:
            SEBoardItemInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("parent", mode="before")
    def validate_parent(cls, value: JsonValue) -> Optional[str]:
        """Check that the parent is absent or a non-empty string.

        Args:
            value (JsonValue): The raw parent.

        Returns:
            Optional[str]: The stripped parent, or ``None``.

        Raises:
            SEBoardItemInvalidParent: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidParent(
                f"Invalid parent: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: JsonValue) -> List[str]:
        """Check that the blocked by are a list of non-empty strings.

        Args:
            value (JsonValue): The raw blocked by.

        Returns:
            List[str]: The stripped blocked by, in order.

        Raises:
            SEBoardItemInvalidBlockedBy: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEBoardItemInvalidBlockedBy(
                f"Invalid blocked by: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("column", mode="before")
    def validate_column(cls, value: JsonValue) -> Optional[TicketState]:
        """Check that the column is a ``TicketState`` or its string value, or absent.

        Args:
            value (JsonValue): The raw column.

        Returns:
            Optional[TicketState]: The column.

        Raises:
            SEBoardItemInvalidColumn: If the value is not a ``TicketState``.
        """
        if value is None:
            return None
        if isinstance(value, TicketState):
            return value
        if isinstance(value, str) and value in {member.value for member in TicketState}:
            return TicketState(value)
        raise SEBoardItemInvalidColumn(
            f"Invalid column: {value!r}.",
            f"Must be one of {', '.join(member.value for member in TicketState)}.",
        )

    @field_validator("closed", mode="before")
    def validate_closed(cls, value: JsonValue) -> bool:
        """Check that the closed flag is a boolean.

        Args:
            value (JsonValue): The raw closed flag.

        Returns:
            bool: The flag, ``False`` when absent.

        Raises:
            SEBoardItemInvalidClosed: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBoardItemInvalidClosed(
                f"Invalid closed: {value!r}.",
                "Must be a boolean.",
            )
        return value

    @field_validator("assignee", mode="before")
    def validate_assignee(cls, value: JsonValue) -> Optional[ToolAccount]:
        """Check that the assignee is a ``ToolAccount``, its dict, or absent.

        Args:
            value (JsonValue): The raw assignee.

        Returns:
            Optional[ToolAccount]: The account, or ``None``.

        Raises:
            SEBoardItemInvalidAssignee: If the value is none of these.
        """
        if value is None or isinstance(value, ToolAccount):
            return value
        if isinstance(value, dict):
            return ToolAccount.model_validate(value)
        raise SEBoardItemInvalidAssignee(
            f"Invalid assignee: {value!r}.",
            "Must be a ToolAccount, its mapping or None.",
        )

    @field_validator("milestone", mode="before")
    def validate_milestone(cls, value: JsonValue) -> Optional[str]:
        """Check that the milestone is absent or a non-empty string.

        Args:
            value (JsonValue): The raw milestone.

        Returns:
            Optional[str]: The stripped milestone, or ``None``.

        Raises:
            SEBoardItemInvalidMilestone: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidMilestone(
                f"Invalid milestone: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("pull_request", mode="before")
    def validate_pull_request(cls, value: JsonValue) -> Optional[str]:
        """Check that the pull request is absent or a non-empty string.

        Args:
            value (JsonValue): The raw pull request.

        Returns:
            Optional[str]: The stripped pull request, or ``None``.

        Raises:
            SEBoardItemInvalidPullRequest: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEBoardItemInvalidPullRequest(
                f"Invalid pull request: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> List[str]:
        """Check that the labels are a list of non-empty strings.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            List[str]: The stripped labels, in order.

        Raises:
            SEBoardItemInvalidLabels: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEBoardItemInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [item.strip() for item in value if isinstance(item, str)]
