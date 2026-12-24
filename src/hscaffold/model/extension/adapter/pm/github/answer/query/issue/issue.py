from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.exception import SEIssueAnswerInvalidNode
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode


class IssueAnswer(GitHubAnswer):
    """The answer to the Issue document: one issue with its project items, ``None`` when the id is no issue.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document, ``Issue``.
        node (Optional[IssueNode]): The issue, ``None`` when the id is no issue.
    """

    DOCUMENT: ClassVar[str] = "Issue"

    node: Optional[IssueNode] = Field(default=None, description="The issue, ``None`` when the id is no issue.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("node", mode="before")
    def validate_node(cls, value: JsonValue) -> JsonValue:
        """Check that the node is absent or an object.

        Args:
            value (JsonValue): The raw node.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEIssueAnswerInvalidNode: If the value is neither ``None`` nor a IssueNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, IssueNode)):
            raise SEIssueAnswerInvalidNode(
                f"Invalid node: {value!r}.",
                "Must be a IssueNode object or null.",
            )
        return value
