from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.payload.payload import LinearPayload
from hscaffold.model.extension.adapter.pm.linear.payload.project.exception import SELinearProjectPayloadInvalidProject
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject


class LinearProjectPayload(LinearPayload):
    """The payload of ``ProjectCreate`` and ``ProjectUpdate``: ``{ success project { id name state } }``.

    Attributes:
        project (Optional[LinearProject]): The project the mutation wrote.

    Notes:
        Inherits ``success``. ``project`` is nullable in Linear's schema.
    """

    project: Optional[LinearProject] = Field(default=None, description="The project the mutation wrote.")

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> Optional[LinearProject]:
        """Check that the project is ``None``, a ``LinearProject`` or its mapping.

        Args:
            value (JsonValue): The raw project.

        Returns:
            Optional[LinearProject]: The project, or ``None``.

        Raises:
            SELinearProjectPayloadInvalidProject: If the value is neither ``None``, a ``LinearProject`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearProject):
            return value
        if isinstance(value, dict):
            return LinearProject.model_validate(value)
        raise SELinearProjectPayloadInvalidProject(
            f"Invalid project: {value!r}.",
            "Must be a project.",
        )
