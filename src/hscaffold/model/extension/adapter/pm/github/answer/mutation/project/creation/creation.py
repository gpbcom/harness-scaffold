from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.creation.exception import (
    SECreateProjectAnswerInvalidCreateProjectV2,
)
from hscaffold.model.extension.adapter.pm.github.payload.project.project import ProjectPayload


class CreateProjectAnswer(GitHubAnswer):
    """The answer to the CreateProject document: the project created, with its Status field.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        create_project_v2 (ProjectPayload): The project created.
    """

    DOCUMENT: ClassVar[str] = "CreateProject"

    create_project_v2: ProjectPayload = Field(description="The project created.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("create_project_v2", mode="before")
    def validate_create_project_v2(cls, value: JsonValue) -> JsonValue:
        """Check that the create project v2 is an object.

        Args:
            value (JsonValue): The raw create project v2.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SECreateProjectAnswerInvalidCreateProjectV2: If the value is not a ProjectPayload object.
        """
        if not isinstance(value, (dict, ProjectPayload)):
            raise SECreateProjectAnswerInvalidCreateProjectV2(
                f"Invalid create project v2: {value!r}.",
                "Must be a ProjectPayload object.",
            )
        return value
