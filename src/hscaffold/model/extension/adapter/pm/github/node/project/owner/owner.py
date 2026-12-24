from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.project.owner.exception import (
    SEProjectOwnerNodeInvalidProjectsV2,
)
from hscaffold.model.extension.adapter.pm.github.node.project.project import ProjectNode


class ProjectOwnerNode(GitHubGraphqlModel):
    """The owner of the repository as the Projects document reads it (``ProjectV2Owner``): one page of its projects.

    Attributes:
        projects_v2 (NodePage[ProjectNode]): The page of the owner's projects.
    """

    projects_v2: NodePage[ProjectNode] = Field(description="The page of the owner's projects.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("projects_v2", mode="before")
    def validate_projects_v2(cls, value: JsonValue) -> JsonValue:
        """Check that the page of projects is an object.

        Args:
            value (JsonValue): The raw projects v2.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SEProjectOwnerNodeInvalidProjectsV2: If the value is not an object.
        """
        if not isinstance(value, (dict, NodePage)):
            raise SEProjectOwnerNodeInvalidProjectsV2(
                f"Invalid projects v2: {value!r}.",
                "Must be a NodePage[ProjectNode] object.",
            )
        return value
