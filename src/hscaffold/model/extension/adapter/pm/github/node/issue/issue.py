from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.connection.connection import NodeConnection
from hscaffold.model.extension.adapter.pm.github.node.issue.exception import (
    SEIssueNodeInvalidAssignees,
    SEIssueNodeInvalidBody,
    SEIssueNodeInvalidClosed,
    SEIssueNodeInvalidId,
    SEIssueNodeInvalidLabels,
    SEIssueNodeInvalidMilestone,
    SEIssueNodeInvalidNumber,
    SEIssueNodeInvalidParent,
    SEIssueNodeInvalidProjectItems,
    SEIssueNodeInvalidTitle,
    SEIssueNodeInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.github.node.issue.milestone.milestone import MilestoneNode
from hscaffold.model.extension.adapter.pm.github.node.issue.parent.parent import ParentNode
from hscaffold.model.extension.adapter.pm.github.node.issue.placement.placement import PlacementNode
from hscaffold.model.extension.adapter.pm.github.node.label.label import LabelNode
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode


class IssueNode(GitHubGraphqlModel):
    """An issue as every issue document selects it.

    Attributes:
        id (str): The node id of the issue.
        number (int): The number of the issue in its repository.
        title (str): The title of the issue.
        url (str): The web address of the issue.
        body (str): The body of the issue, as sent.
        closed (bool): Whether the issue is closed.
        assignees (NodeConnection[UserNode]): The users assigned to the issue.
        labels (NodeConnection[LabelNode]): The labels of the issue.
        milestone (Optional[MilestoneNode]): The milestone of the issue, if any.
        parent (Optional[ParentNode]): The parent issue, if the issue is a sub-issue.
        project_items (Optional[NodeConnection[PlacementNode]]): The entries of the issue on projects, if selected.
    """

    id: str = Field(description="The node id of the issue.")
    number: int = Field(description="The number of the issue in its repository.")
    title: str = Field(description="The title of the issue.")
    url: str = Field(description="The web address of the issue.")
    body: str = Field(default="", description="The body of the issue, as sent.")
    closed: bool = Field(description="Whether the issue is closed.")
    assignees: NodeConnection[UserNode] = Field(description="The users assigned to the issue.")
    labels: NodeConnection[LabelNode] = Field(description="The labels of the issue.")
    milestone: Optional[MilestoneNode] = Field(default=None, description="The milestone of the issue, if any.")
    parent: Optional[ParentNode] = Field(default=None, description="The parent issue, if the issue is a sub-issue.")
    project_items: Optional[NodeConnection[PlacementNode]] = Field(
        default=None, description="The entries of the issue on projects, if selected."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEIssueNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEIssueNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that the number is an integer of 1 or more.

        Args:
            value (JsonValue): The raw number.

        Returns:
            int: The number.

        Raises:
            SEIssueNodeInvalidNumber: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEIssueNodeInvalidNumber(
                f"Invalid number: {value!r}.",
                "Must be an integer of 1 or more.",
            )
        return value

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEIssueNodeInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEIssueNodeInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that the url is a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            str: The stripped url.

        Raises:
            SEIssueNodeInvalidUrl: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEIssueNodeInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("body", mode="before")
    def validate_body(cls, value: JsonValue) -> str:
        """Check that the body is a string, kept as sent.

        Args:
            value (JsonValue): The raw body.

        Returns:
            str: The body unchanged, empty for ``None``.

        Raises:
            SEIssueNodeInvalidBody: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEIssueNodeInvalidBody(
                f"Invalid body: {value!r}.",
                "Must be a string.",
            )
        return value

    @field_validator("closed", mode="before")
    def validate_closed(cls, value: JsonValue) -> bool:
        """Check that the closed flag is a boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SEIssueNodeInvalidClosed: If the value is not a boolean.
        """
        if not isinstance(value, bool):
            raise SEIssueNodeInvalidClosed(
                f"Invalid closed: {value!r}.",
                "Must be a boolean.",
            )
        return value

    @field_validator("assignees", mode="before")
    def validate_assignees(cls, value: JsonValue) -> JsonValue:
        """Check that the assignees are an object.

        Args:
            value (JsonValue): The raw assignees.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEIssueNodeInvalidAssignees: If the value is not a NodeConnection[UserNode] object.
        """
        if not isinstance(value, (dict, NodeConnection)):
            raise SEIssueNodeInvalidAssignees(
                f"Invalid assignees: {value!r}.",
                "Must be a NodeConnection[UserNode] object.",
            )
        return value

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> JsonValue:
        """Check that the labels are an object.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEIssueNodeInvalidLabels: If the value is not a NodeConnection[LabelNode] object.
        """
        if not isinstance(value, (dict, NodeConnection)):
            raise SEIssueNodeInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a NodeConnection[LabelNode] object.",
            )
        return value

    @field_validator("milestone", mode="before")
    def validate_milestone(cls, value: JsonValue) -> JsonValue:
        """Check that the milestone is absent or an object.

        Args:
            value (JsonValue): The raw milestone.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEIssueNodeInvalidMilestone: If the value is neither ``None`` nor a MilestoneNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, MilestoneNode)):
            raise SEIssueNodeInvalidMilestone(
                f"Invalid milestone: {value!r}.",
                "Must be a MilestoneNode object or null.",
            )
        return value

    @field_validator("parent", mode="before")
    def validate_parent(cls, value: JsonValue) -> JsonValue:
        """Check that the parent is absent or an object.

        Args:
            value (JsonValue): The raw parent.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEIssueNodeInvalidParent: If the value is neither ``None`` nor a ParentNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, ParentNode)):
            raise SEIssueNodeInvalidParent(
                f"Invalid parent: {value!r}.",
                "Must be a ParentNode object or null.",
            )
        return value

    @field_validator("project_items", mode="before")
    def validate_project_items(cls, value: JsonValue) -> JsonValue:
        """Check that the project items are absent or an object.

        Args:
            value (JsonValue): The raw project items.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEIssueNodeInvalidProjectItems: If the value is neither ``None`` nor a NodeConnection[PlacementNode] object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, NodeConnection)):
            raise SEIssueNodeInvalidProjectItems(
                f"Invalid project items: {value!r}.",
                "Must be a NodeConnection[PlacementNode] object or null.",
            )
        return value
