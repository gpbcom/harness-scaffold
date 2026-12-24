from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.issue.inverse.exception import (
    SELinearInverseRelationInvalidIssue,
    SELinearInverseRelationInvalidType,
)
from hscaffold.model.extension.adapter.pm.linear.issue.reference.reference import LinearIssueReference
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearInverseRelation(LinearModel):
    """One node of an issue's ``inverseRelations``: ``{ type issue { id title } }``.

    Attributes:
        type (str): The type of the relation.
        issue (LinearIssueReference): The other issue of the relation.

    Notes:
        ``type`` stays a string; the reader keeps the ``blocks`` ones.
    """

    type: str = Field(description="The type of the relation.")
    issue: LinearIssueReference = Field(description="The other issue of the relation.")

    @field_validator("type", mode="before")
    def validate_type(cls, value: JsonValue) -> str:
        """Check that the type is a non-empty string.

        Args:
            value (JsonValue): The raw type.

        Returns:
            str: The stripped type.

        Raises:
            SELinearInverseRelationInvalidType: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearInverseRelationInvalidType(
                f"Invalid type: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("issue", mode="before")
    def validate_issue(cls, value: JsonValue) -> LinearIssueReference:
        """Check that the issue is a ``LinearIssueReference`` or its mapping.

        Args:
            value (JsonValue): The raw issue.

        Returns:
            LinearIssueReference: The issue.

        Raises:
            SELinearInverseRelationInvalidIssue: If the value is neither a ``LinearIssueReference`` nor a mapping.
        """
        if isinstance(value, LinearIssueReference):
            return value
        if isinstance(value, dict):
            return LinearIssueReference.model_validate(value)
        raise SELinearInverseRelationInvalidIssue(
            f"Invalid issue: {value!r}.",
            "Must be an issue reference mapping.",
        )
