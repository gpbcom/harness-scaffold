from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.exception import (
    SERepositoryAnswerInvalidRepository,
)
from hscaffold.model.extension.adapter.pm.github.node.repository.repository import RepositoryNode


class RepositoryAnswer(GitHubAnswer):
    """The answer to the Repository document: the repository, its owner and one page of its labels.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document, ``Repository``.
        repository (RepositoryNode): The repository, its owner and one page of its labels.
    """

    DOCUMENT: ClassVar[str] = "Repository"

    repository: RepositoryNode = Field(description="The repository, its owner and one page of its labels.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("repository", mode="before")
    def validate_repository(cls, value: JsonValue) -> JsonValue:
        """Check that the repository is an object.

        Args:
            value (JsonValue): The raw repository.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SERepositoryAnswerInvalidRepository: If the value is not an object.
        """
        if not isinstance(value, (dict, RepositoryNode)):
            raise SERepositoryAnswerInvalidRepository(
                f"Invalid repository: {value!r}.",
                "Must be a RepositoryNode object.",
            )
        return value
