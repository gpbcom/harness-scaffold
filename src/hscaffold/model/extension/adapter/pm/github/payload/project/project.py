from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.project.project import ProjectNode
from hscaffold.model.extension.adapter.pm.github.payload.project.exception import (
    SEProjectPayloadInvalidProjectV2,
)


class ProjectPayload(GitHubGraphqlModel):
    """The payload of CreateProject: the project created.

    Attributes:
        project_v2 (ProjectNode): The project created.
    """

    project_v2: ProjectNode = Field(description="The project created.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("project_v2", mode="before")
    def validate_project_v2(cls, value: JsonValue) -> JsonValue:
        """Check that the project v2 is an object.

        Args:
            value (JsonValue): The raw project v2.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEProjectPayloadInvalidProjectV2: If the value is not a ProjectNode object.
        """
        if not isinstance(value, (dict, ProjectNode)):
            raise SEProjectPayloadInvalidProjectV2(
                f"Invalid project v2: {value!r}.",
                "Must be a ProjectNode object.",
            )
        return value
