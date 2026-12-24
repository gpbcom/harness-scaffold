from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.issue.relation.exception import (
    SELinearIssueRelationInvalidId,
    SELinearIssueRelationInvalidType,
)
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearIssueRelation(LinearModel):
    """The relation ``IssueRelationCreate`` creates: ``issueRelation { id type }``.

    Attributes:
        id (str): Linear's id of the relation.
        type (str): The kind of the relation.
    """

    id: str = Field(description="Linear's id of the relation.")
    type: str = Field(description="The kind of the relation.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearIssueRelationInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueRelationInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("type", mode="before")
    def validate_type(cls, value: JsonValue) -> str:
        """Check that the type is a non-empty string.

        Args:
            value (JsonValue): The raw type.

        Returns:
            str: The stripped type.

        Raises:
            SELinearIssueRelationInvalidType: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueRelationInvalidType(
                f"Invalid type: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
