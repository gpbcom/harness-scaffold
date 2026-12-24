from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.exception import SELinearProjectsAnswerInvalidProjects
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject


class LinearProjectsAnswer(LinearAnswer):
    """The ``data`` of ``Projects`` (``LinearGraphqlClient.PROJECTS``): ``{ projects { nodes { id name state } pageInfo { ... } } }``.

    Attributes:
        projects (LinearPage[LinearProject]): One page of the projects.
    """  # noqa: E501

    projects: LinearPage[LinearProject] = Field(description="One page of the projects.")

    @field_validator("projects", mode="before")
    def validate_projects(cls, value: JsonValue) -> LinearPage[LinearProject]:
        """Check that the projects are a ``LinearPage[LinearProject]`` or its mapping.

        Args:
            value (JsonValue): The raw projects.

        Returns:
            LinearPage[LinearProject]: The projects.

        Raises:
            SELinearProjectsAnswerInvalidProjects: If the value is neither a ``LinearPage[LinearProject]``
                nor a mapping.
        """
        model: Type[LinearPage[LinearProject]] = LinearPage[LinearProject]
        if isinstance(value, model):
            return value
        if isinstance(value, dict):
            return LinearPage[LinearProject].model_validate(value)
        raise SELinearProjectsAnswerInvalidProjects(
            f"Invalid projects: {value!r}.",
            "Must be a page of projects.",
        )
