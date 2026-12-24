from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.repository.backlog.exception import (
    SEBacklogNodeInvalidIssues,
)


class BacklogNode(GitHubGraphqlModel):
    """The repository as the RepositoryIssues document reads it: one page of its issues, open and closed.

    Attributes:
        issues (NodePage[IssueNode]): The page of the repository's issues, open and closed.
    """

    issues: NodePage[IssueNode] = Field(description="The page of the repository's issues, open and closed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("issues", mode="before")
    def validate_issues(cls, value: JsonValue) -> JsonValue:
        """Check that the page of issues is an object.

        Args:
            value (JsonValue): The raw issues.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SEBacklogNodeInvalidIssues: If the value is not an object.
        """
        if not isinstance(value, (dict, NodePage)):
            raise SEBacklogNodeInvalidIssues(
                f"Invalid issues: {value!r}.",
                "Must be a NodePage[IssueNode] object.",
            )
        return value
