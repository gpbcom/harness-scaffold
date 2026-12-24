from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.creation.exception import (
    SECreateIssueAnswerInvalidCreateIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload


class CreateIssueAnswer(GitHubAnswer):
    """The answer to the CreateIssue document: the issue created.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        create_issue (IssuePayload): The issue created.
    """

    DOCUMENT: ClassVar[str] = "CreateIssue"

    create_issue: IssuePayload = Field(description="The issue created.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("create_issue", mode="before")
    def validate_create_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the create issue is an object.

        Args:
            value (JsonValue): The raw create issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SECreateIssueAnswerInvalidCreateIssue: If the value is not a IssuePayload object.
        """
        if not isinstance(value, (dict, IssuePayload)):
            raise SECreateIssueAnswerInvalidCreateIssue(
                f"Invalid create issue: {value!r}.",
                "Must be a IssuePayload object.",
            )
        return value
