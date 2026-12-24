from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.page.exception import SELinearIssuesAnswerInvalidIssues
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue


class LinearIssuesAnswer(LinearAnswer):
    """The ``data`` of ``Issues`` (``LinearGraphqlClient.ISSUES``): ``{ issues { nodes { ...ISSUE_LIST_FIELDS } pageInfo { ... } } }``.

    Attributes:
        issues (LinearPage[LinearIssue]): One page of the issues.
    """  # noqa: E501

    issues: LinearPage[LinearIssue] = Field(description="One page of the issues.")

    @field_validator("issues", mode="before")
    def validate_issues(cls, value: JsonValue) -> LinearPage[LinearIssue]:
        """Check that the issues is a ``LinearPage[LinearIssue]`` or its mapping.

        Args:
            value (JsonValue): The raw issues.

        Returns:
            LinearPage[LinearIssue]: The issues.

        Raises:
            SELinearIssuesAnswerInvalidIssues: If the value is neither a ``LinearPage[LinearIssue]`` nor a mapping.
        """
        page: Type[LinearPage[LinearIssue]] = LinearPage[LinearIssue]
        if isinstance(value, page):
            return value
        if isinstance(value, dict):
            return LinearPage[LinearIssue].model_validate(value)
        raise SELinearIssuesAnswerInvalidIssues(
            f"Invalid issues: {value!r}.",
            "Must be a page of issues.",
        )
