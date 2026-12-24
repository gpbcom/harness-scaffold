from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.create.exception import (
    SELinearIssueCreateAnswerInvalidIssueCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.issue.issue import LinearIssuePayload


class LinearIssueCreateAnswer(LinearAnswer):
    """The ``data`` of ``IssueCreate`` (``LinearGraphqlClient.ISSUE_CREATE``): ``{ issueCreate { success issue { ... } } }``.

    Attributes:
        issue_create (LinearIssuePayload): The payload of the creation.
    """  # noqa: E501

    issue_create: LinearIssuePayload = Field(description="The payload of the creation.")

    @field_validator("issue_create", mode="before")
    def validate_issue_create(cls, value: JsonValue) -> LinearIssuePayload:
        """Check that the issue create is a ``LinearIssuePayload`` or its mapping.

        Args:
            value (JsonValue): The raw issue create.

        Returns:
            LinearIssuePayload: The issue create.

        Raises:
            SELinearIssueCreateAnswerInvalidIssueCreate: If the value is neither a ``LinearIssuePayload`` nor a mapping.
        """
        if isinstance(value, LinearIssuePayload):
            return value
        if isinstance(value, dict):
            return LinearIssuePayload.model_validate(value)
        raise SELinearIssueCreateAnswerInvalidIssueCreate(
            f"Invalid issue create: {value!r}.",
            "Must be an issue payload.",
        )
