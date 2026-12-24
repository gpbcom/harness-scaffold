from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.closure.exception import (
    SECloseIssueAnswerInvalidCloseIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload


class CloseIssueAnswer(GitHubAnswer):
    """The answer to the CloseIssue document: the issue closed.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        close_issue (IssuePayload): The issue closed.
    """

    DOCUMENT: ClassVar[str] = "CloseIssue"

    close_issue: IssuePayload = Field(description="The issue closed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("close_issue", mode="before")
    def validate_close_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the close issue is an object.

        Args:
            value (JsonValue): The raw close issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SECloseIssueAnswerInvalidCloseIssue: If the value is not a IssuePayload object.
        """
        if not isinstance(value, (dict, IssuePayload)):
            raise SECloseIssueAnswerInvalidCloseIssue(
                f"Invalid close issue: {value!r}.",
                "Must be a IssuePayload object.",
            )
        return value
