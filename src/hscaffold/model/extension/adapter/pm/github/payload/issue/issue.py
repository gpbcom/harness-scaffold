from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from hscaffold.model.extension.adapter.pm.github.payload.issue.exception import SEIssuePayloadInvalidIssue


class IssuePayload(GitHubGraphqlModel):
    """The payload of CreateIssue, UpdateIssue and CloseIssue: the issue as it now is.

    Attributes:
        issue (IssueNode): The issue as it now is.
    """

    issue: IssueNode = Field(description="The issue as it now is.")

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
            SEIssuePayloadInvalidIssue: If the value is not a IssueNode object.
        """
        if not isinstance(value, (dict, IssueNode)):
            raise SEIssuePayloadInvalidIssue(
                f"Invalid issue: {value!r}.",
                "Must be a IssueNode object.",
            )
        return value
