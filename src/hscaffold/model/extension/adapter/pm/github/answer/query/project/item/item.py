from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.item.exception import (
    SEProjectItemsAnswerInvalidNode,
)
from hscaffold.model.extension.adapter.pm.github.node.project.board.board import BoardNode


class ProjectItemsAnswer(GitHubAnswer):
    """The answer to the ProjectItems document: one page of the items of a project, None when the id is no project.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        node (Optional[BoardNode]): The project with its page of items, None when the id is no project.
    """

    DOCUMENT: ClassVar[str] = "ProjectItems"

    node: Optional[BoardNode] = Field(default=None, description="The project with its page of items.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("node", mode="before")
    def validate_node(cls, value: JsonValue) -> JsonValue:
        """Check that the node is absent or an object.

        Args:
            value (JsonValue): The raw node.

        Returns:
            JsonValue: ``None`` when it is absent or an empty object, else the object unchanged, for pydantic to build.

        Raises:
            SEProjectItemsAnswerInvalidNode: If the value is neither ``None`` nor a BoardNode object.

        Notes:
            - GitHub answers an empty object for a node of a type the fragment does not select, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, BoardNode)):
            raise SEProjectItemsAnswerInvalidNode(
                f"Invalid node: {value!r}.",
                "Must be a BoardNode object or null.",
            )
        return value
