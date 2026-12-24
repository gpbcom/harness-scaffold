from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.update.exception import (
    SELinearIssueUpdateAnswerInvalidIssueUpdate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.issue.issue import LinearIssuePayload


class LinearIssueUpdateAnswer(LinearAnswer):
    """The ``data`` of ``IssueUpdate`` (``LinearGraphqlClient.ISSUE_UPDATE``): ``{ issueUpdate { success issue { ... } } }``.

    Attributes:
        issue_update (LinearIssuePayload): The payload of the update.
    """  # noqa: E501

    issue_update: LinearIssuePayload = Field(description="The payload of the update.")

    @field_validator("issue_update", mode="before")
    def validate_issue_update(cls, value: JsonValue) -> LinearIssuePayload:
        """Check that the issue update is a ``LinearIssuePayload`` or its mapping.

        Args:
            value (JsonValue): The raw issue update.

        Returns:
            LinearIssuePayload: The issue update.

        Raises:
            SELinearIssueUpdateAnswerInvalidIssueUpdate: If the value is neither a ``LinearIssuePayload`` nor a mapping.
        """
        if isinstance(value, LinearIssuePayload):
            return value
        if isinstance(value, dict):
            return LinearIssuePayload.model_validate(value)
        raise SELinearIssueUpdateAnswerInvalidIssueUpdate(
            f"Invalid issue update: {value!r}.",
            "Must be an issue payload.",
        )
