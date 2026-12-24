from __future__ import annotations

# Standard library imports
from typing import Optional, Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.account.account import LinearAccount
from hscaffold.model.extension.adapter.pm.linear.connection.connection import LinearConnection
from hscaffold.model.extension.adapter.pm.linear.issue.exception import (
    SELinearIssueInvalidAssignee,
    SELinearIssueInvalidDescription,
    SELinearIssueInvalidId,
    SELinearIssueInvalidIdentifier,
    SELinearIssueInvalidInverseRelations,
    SELinearIssueInvalidLabels,
    SELinearIssueInvalidParent,
    SELinearIssueInvalidPriority,
    SELinearIssueInvalidProject,
    SELinearIssueInvalidState,
    SELinearIssueInvalidTitle,
    SELinearIssueInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.linear.issue.inverse.inverse import LinearInverseRelation
from hscaffold.model.extension.adapter.pm.linear.issue.reference.reference import LinearIssueReference
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject
from hscaffold.model.extension.adapter.pm.linear.state.state import LinearState


class LinearIssue(LinearModel):
    """One Linear issue as ``Issue``, ``Issues``, ``IssueCreate`` and ``IssueUpdate`` select it.

    Attributes:
        id (str): Linear's id of the issue.
        identifier (str): The human identifier of the issue, as ``ENG-12``.
        title (str): The title of the issue.
        description (Optional[str]): The body of the issue.
        url (str): The address of the issue.
        priority (float): The priority of the issue.
        state (LinearState): The workflow state of the issue.
        assignee (Optional[LinearAccount]): The assignee of the issue.
        project (Optional[LinearProject]): The project of the issue.
        parent (Optional[LinearIssueReference]): The parent of the issue.
        labels (LinearConnection[LinearLabel]): The labels of the issue.
        inverse_relations (LinearConnection[LinearInverseRelation]): The relations that point to the issue.

    Notes:
        - Mirrors exactly ``id identifier title description url priority state { id name type }
          assignee { id name displayName email } project { id name state } parent { id title }
          labels(first: N) { nodes { id name } } inverseRelations(first: N) { nodes { type issue { id title } } }``.
        - ``ISSUE_FIELDS`` and ``ISSUE_LIST_FIELDS`` differ only in their ``first:`` counts.
    """

    id: str = Field(description="Linear's id of the issue.")
    identifier: str = Field(description="The human identifier of the issue, as ``ENG-12``.")
    title: str = Field(description="The title of the issue.")
    description: Optional[str] = Field(default=None, description="The body of the issue.")
    url: str = Field(description="The address of the issue.")
    priority: float = Field(description="The priority of the issue.")
    state: LinearState = Field(description="The workflow state of the issue.")
    assignee: Optional[LinearAccount] = Field(default=None, description="The assignee of the issue.")
    project: Optional[LinearProject] = Field(default=None, description="The project of the issue.")
    parent: Optional[LinearIssueReference] = Field(default=None, description="The parent of the issue.")
    labels: LinearConnection[LinearLabel] = Field(description="The labels of the issue.")
    inverse_relations: LinearConnection[LinearInverseRelation] = Field(
        description="The relations that point to the issue."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearIssueInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("identifier", mode="before")
    def validate_identifier(cls, value: JsonValue) -> str:
        """Check that the identifier is a non-empty string.

        Args:
            value (JsonValue): The raw identifier.

        Returns:
            str: The stripped identifier.

        Raises:
            SELinearIssueInvalidIdentifier: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueInvalidIdentifier(
                f"Invalid identifier: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SELinearIssueInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> Optional[str]:
        """Check that the description is absent or a string.

        Args:
            value (JsonValue): The raw description.

        Returns:
            Optional[str]: The description, unchanged, or ``None``.

        Raises:
            SELinearIssueInvalidDescription: If the value is neither ``None`` nor a string.
        """
        if value is None or isinstance(value, str):
            return value
        raise SELinearIssueInvalidDescription(
            f"Invalid description: {value!r}.",
            "Must be a string.",
        )

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that the url is a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            str: The stripped url.

        Raises:
            SELinearIssueInvalidUrl: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("priority", mode="before")
    def validate_priority(cls, value: JsonValue) -> float:
        """Check that the priority is a number.

        Args:
            value (JsonValue): The raw priority.

        Returns:
            float: The priority.

        Raises:
            SELinearIssueInvalidPriority: If the value is not a number, or is a boolean.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise SELinearIssueInvalidPriority(
                f"Invalid priority: {value!r}.",
                "Must be a number.",
            )
        return float(value)

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> LinearState:
        """Check that the state is a ``LinearState`` or its mapping.

        Args:
            value (JsonValue): The raw state.

        Returns:
            LinearState: The state.

        Raises:
            SELinearIssueInvalidState: If the value is neither a ``LinearState`` nor a mapping.
        """
        if isinstance(value, LinearState):
            return value
        if isinstance(value, dict):
            return LinearState.model_validate(value)
        raise SELinearIssueInvalidState(
            f"Invalid state: {value!r}.",
            "Must be a state mapping.",
        )

    @field_validator("assignee", mode="before")
    def validate_assignee(cls, value: JsonValue) -> Optional[LinearAccount]:
        """Check that the assignee is absent, a ``LinearAccount`` or its mapping.

        Args:
            value (JsonValue): The raw assignee.

        Returns:
            Optional[LinearAccount]: The assignee, or ``None``.

        Raises:
            SELinearIssueInvalidAssignee: If the value is neither ``None``, a ``LinearAccount`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearAccount):
            return value
        if isinstance(value, dict):
            return LinearAccount.model_validate(value)
        raise SELinearIssueInvalidAssignee(
            f"Invalid assignee: {value!r}.",
            "Must be an account mapping.",
        )

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> Optional[LinearProject]:
        """Check that the project is absent, a ``LinearProject`` or its mapping.

        Args:
            value (JsonValue): The raw project.

        Returns:
            Optional[LinearProject]: The project, or ``None``.

        Raises:
            SELinearIssueInvalidProject: If the value is neither ``None``, a ``LinearProject`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearProject):
            return value
        if isinstance(value, dict):
            return LinearProject.model_validate(value)
        raise SELinearIssueInvalidProject(
            f"Invalid project: {value!r}.",
            "Must be a project mapping.",
        )

    @field_validator("parent", mode="before")
    def validate_parent(cls, value: JsonValue) -> Optional[LinearIssueReference]:
        """Check that the parent is absent, a ``LinearIssueReference`` or its mapping.

        Args:
            value (JsonValue): The raw parent.

        Returns:
            Optional[LinearIssueReference]: The parent, or ``None``.

        Raises:
            SELinearIssueInvalidParent: If the value is neither ``None``, a ``LinearIssueReference`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearIssueReference):
            return value
        if isinstance(value, dict):
            return LinearIssueReference.model_validate(value)
        raise SELinearIssueInvalidParent(
            f"Invalid parent: {value!r}.",
            "Must be an issue reference mapping.",
        )

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> LinearConnection[LinearLabel]:
        """Check that the labels is a ``LinearConnection[LinearLabel]`` or its mapping.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            LinearConnection[LinearLabel]: The labels.

        Raises:
            SELinearIssueInvalidLabels: If the value is neither a ``LinearConnection[LinearLabel]`` nor a mapping.
        """
        connection: Type[LinearConnection[LinearLabel]] = LinearConnection[LinearLabel]
        if isinstance(value, connection):
            return value
        if isinstance(value, dict):
            return LinearConnection[LinearLabel].model_validate(value)
        raise SELinearIssueInvalidLabels(
            f"Invalid labels: {value!r}.",
            "Must be a connection of labels.",
        )

    @field_validator("inverse_relations", mode="before")
    def validate_inverse_relations(cls, value: JsonValue) -> LinearConnection[LinearInverseRelation]:
        """Check that the inverse relations is a ``LinearConnection[LinearInverseRelation]`` or its mapping.

        Args:
            value (JsonValue): The raw inverse relations.

        Returns:
            LinearConnection[LinearInverseRelation]: The inverse relations.

        Raises:
            SELinearIssueInvalidInverseRelations: If the value is neither a ``LinearConnection[LinearInverseRelation]``
                nor a mapping.
        """
        connection: Type[LinearConnection[LinearInverseRelation]] = LinearConnection[LinearInverseRelation]
        if isinstance(value, connection):
            return value
        if isinstance(value, dict):
            return LinearConnection[LinearInverseRelation].model_validate(value)
        raise SELinearIssueInvalidInverseRelations(
            f"Invalid inverse relations: {value!r}.",
            "Must be a connection of relations.",
        )
