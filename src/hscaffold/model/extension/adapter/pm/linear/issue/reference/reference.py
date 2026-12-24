from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.issue.reference.exception import (
    SELinearIssueReferenceInvalidId,
    SELinearIssueReferenceInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearIssueReference(LinearModel):
    """Another issue named by an issue: ``{ id title }``.

    Attributes:
        id (str): Linear's id of the issue.
        title (str): The title of the issue.

    Notes:
        The ``parent`` of an issue and the ``issue`` of an inverse relation.
    """

    id: str = Field(description="Linear's id of the issue.")
    title: str = Field(description="The title of the issue.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearIssueReferenceInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueReferenceInvalidId(
                f"Invalid id: {value!r}.",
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
            SELinearIssueReferenceInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearIssueReferenceInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
