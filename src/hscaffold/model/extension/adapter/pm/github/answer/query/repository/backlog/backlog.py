from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.backlog.exception import (
    SERepositoryIssuesAnswerInvalidRepository,
)
from hscaffold.model.extension.adapter.pm.github.node.repository.backlog.backlog import BacklogNode


class RepositoryIssuesAnswer(GitHubAnswer):
    """The answer to the RepositoryIssues document: one page of the issues of the repository.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document, ``RepositoryIssues``.
        repository (BacklogNode): The repository with one page of its issues.
    """

    DOCUMENT: ClassVar[str] = "RepositoryIssues"

    repository: BacklogNode = Field(description="The repository with one page of its issues.")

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
            SERepositoryIssuesAnswerInvalidRepository: If the value is not an object.
        """
        if not isinstance(value, (dict, BacklogNode)):
            raise SERepositoryIssuesAnswerInvalidRepository(
                f"Invalid repository: {value!r}.",
                "Must be a BacklogNode object.",
            )
        return value
