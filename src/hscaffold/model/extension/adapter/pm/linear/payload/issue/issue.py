from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue
from hscaffold.model.extension.adapter.pm.linear.payload.issue.exception import SELinearIssuePayloadInvalidIssue
from hscaffold.model.extension.adapter.pm.linear.payload.payload import LinearPayload


class LinearIssuePayload(LinearPayload):
    """The payload of ``IssueCreate`` and ``IssueUpdate``: ``{ success issue { ...ISSUE_FIELDS } }``.

    Attributes:
        issue (Optional[LinearIssue]): The issue the mutation wrote.

    Notes:
        Inherits ``success``. ``issue`` is nullable in Linear's schema, so ``None`` is read, and the adapter refuses it.
    """

    issue: Optional[LinearIssue] = Field(default=None, description="The issue the mutation wrote.")

    @field_validator("issue", mode="before")
    def validate_issue(cls, value: JsonValue) -> Optional[LinearIssue]:
        """Check that the issue is absent, a ``LinearIssue`` or its mapping.

        Args:
            value (JsonValue): The raw issue.

        Returns:
            Optional[LinearIssue]: The issue, or ``None``.

        Raises:
            SELinearIssuePayloadInvalidIssue: If the value is neither ``None``, a ``LinearIssue`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearIssue):
            return value
        if isinstance(value, dict):
            return LinearIssue.model_validate(value)
        raise SELinearIssuePayloadInvalidIssue(
            f"Invalid issue: {value!r}.",
            "Must be an issue mapping.",
        )
