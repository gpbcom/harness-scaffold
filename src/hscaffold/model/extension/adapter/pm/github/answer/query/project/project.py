from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.exception import (
    SEProjectsAnswerInvalidRepositoryOwner,
)
from hscaffold.model.extension.adapter.pm.github.node.project.owner.owner import ProjectOwnerNode


class ProjectsAnswer(GitHubAnswer):
    """The answer to the Projects document: one page of the projects of the owner whose title matches.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        repository_owner (Optional[ProjectOwnerNode]): The owner of the repository, with its page of projects.
    """

    DOCUMENT: ClassVar[str] = "Projects"

    repository_owner: Optional[ProjectOwnerNode] = Field(
        default=None, description="The owner and its page of projects."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("repository_owner", mode="before")
    def validate_repository_owner(cls, value: JsonValue) -> JsonValue:
        """Check that the repository owner is absent or an object.

        Args:
            value (JsonValue): The raw repository owner.

        Returns:
            JsonValue: ``None`` when it is absent or an empty object, else the object unchanged, for pydantic to build.

        Raises:
            SEProjectsAnswerInvalidRepositoryOwner: If the value is neither ``None`` nor a ProjectOwnerNode object.

        Notes:
            - GitHub answers an empty object for a node of a type the fragment does not select, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, ProjectOwnerNode)):
            raise SEProjectsAnswerInvalidRepositoryOwner(
                f"Invalid repository owner: {value!r}.",
                "Must be a ProjectOwnerNode object or null.",
            )
        return value
