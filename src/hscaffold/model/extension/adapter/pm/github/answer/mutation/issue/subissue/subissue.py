from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.subissue.exception import (
    SEAddSubIssueAnswerInvalidAddSubIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.subissue.subissue import SubIssuePayload


class AddSubIssueAnswer(GitHubAnswer):
    """The answer to the AddSubIssue document: the parent and the sub-issue.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        add_sub_issue (SubIssuePayload): The parent issue and the sub-issue.
    """

    DOCUMENT: ClassVar[str] = "AddSubIssue"

    add_sub_issue: SubIssuePayload = Field(description="The parent issue and the sub-issue.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("add_sub_issue", mode="before")
    def validate_add_sub_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the add sub issue is an object.

        Args:
            value (JsonValue): The raw add sub issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEAddSubIssueAnswerInvalidAddSubIssue: If the value is not a SubIssuePayload object.
        """
        if not isinstance(value, (dict, SubIssuePayload)):
            raise SEAddSubIssueAnswerInvalidAddSubIssue(
                f"Invalid add sub issue: {value!r}.",
                "Must be a SubIssuePayload object.",
            )
        return value
