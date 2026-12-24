from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.update.exception import (
    SEUpdateIssueAnswerInvalidUpdateIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload


class UpdateIssueAnswer(GitHubAnswer):
    """The answer to the UpdateIssue document: the issue updated.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        update_issue (IssuePayload): The issue updated.
    """

    DOCUMENT: ClassVar[str] = "UpdateIssue"

    update_issue: IssuePayload = Field(description="The issue updated.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("update_issue", mode="before")
    def validate_update_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the update issue is an object.

        Args:
            value (JsonValue): The raw update issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEUpdateIssueAnswerInvalidUpdateIssue: If the value is not a IssuePayload object.
        """
        if not isinstance(value, (dict, IssuePayload)):
            raise SEUpdateIssueAnswerInvalidUpdateIssue(
                f"Invalid update issue: {value!r}.",
                "Must be a IssuePayload object.",
            )
        return value
