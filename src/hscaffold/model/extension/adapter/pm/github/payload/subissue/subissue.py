from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.subissue.exception import (
    SESubIssuePayloadInvalidIssue,
    SESubIssuePayloadInvalidSubIssue,
)


class SubIssuePayload(GitHubGraphqlModel):
    """The payload of AddSubIssue: the parent issue and the sub-issue.

    Attributes:
        issue (ReferenceNode): The parent issue.
        sub_issue (ReferenceNode): The sub-issue.
    """

    issue: ReferenceNode = Field(description="The parent issue.")
    sub_issue: ReferenceNode = Field(description="The sub-issue.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("issue", mode="before")
    def validate_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the issue is an object.

        Args:
            value (JsonValue): The raw issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SESubIssuePayloadInvalidIssue: If the value is not a ReferenceNode object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SESubIssuePayloadInvalidIssue(
                f"Invalid issue: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value

    @field_validator("sub_issue", mode="before")
    def validate_sub_issue(cls, value: JsonValue) -> JsonValue:
        """Check that the sub issue is an object.

        Args:
            value (JsonValue): The raw sub issue.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SESubIssuePayloadInvalidSubIssue: If the value is not a ReferenceNode object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SESubIssuePayloadInvalidSubIssue(
                f"Invalid sub issue: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value
