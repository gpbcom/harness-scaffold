from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.exception import SELinearIssueAnswerInvalidIssue
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue


class LinearIssueAnswer(LinearAnswer):
    """The ``data`` of ``Issue`` (``LinearGraphqlClient.ISSUE``): ``{ issue { ...ISSUE_FIELDS } }``.

    Attributes:
        issue (LinearIssue): The issue the document selects.

    Notes:
        A missing issue is a GraphQL error, refused by the client before this model is read.
    """

    issue: LinearIssue = Field(description="The issue the document selects.")

    @field_validator("issue", mode="before")
    def validate_issue(cls, value: JsonValue) -> LinearIssue:
        """Check that the issue is a ``LinearIssue`` or its mapping.

        Args:
            value (JsonValue): The raw issue.

        Returns:
            LinearIssue: The issue.

        Raises:
            SELinearIssueAnswerInvalidIssue: If the value is neither a ``LinearIssue`` nor a mapping.
        """
        if isinstance(value, LinearIssue):
            return value
        if isinstance(value, dict):
            return LinearIssue.model_validate(value)
        raise SELinearIssueAnswerInvalidIssue(
            f"Invalid issue: {value!r}.",
            "Must be an issue.",
        )
