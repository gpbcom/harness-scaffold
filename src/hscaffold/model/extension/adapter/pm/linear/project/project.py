from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel
from hscaffold.model.extension.adapter.pm.linear.project.exception import (
    SELinearProjectInvalidId,
    SELinearProjectInvalidName,
    SELinearProjectInvalidState,
)


class LinearProject(LinearModel):
    """One Linear project, the milestone of a phase: ``{ id name state }``.

    Attributes:
        id (str): Linear's id of the project.
        name (str): The name of the project.
        state (str): The state of the project.

    Notes:
        - Node of ``projects``, an issue's ``project`` and the ``project`` of ``ProjectCreate`` and ``ProjectUpdate``.
        - ``state`` stays a string (``planned``, ``started``, ``completed``...).
    """

    id: str = Field(description="Linear's id of the project.")
    name: str = Field(description="The name of the project.")
    state: str = Field(description="The state of the project.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearProjectInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearProjectInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SELinearProjectInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearProjectInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that the state is a non-empty string.

        Args:
            value (JsonValue): The raw state.

        Returns:
            str: The stripped state.

        Raises:
            SELinearProjectInvalidState: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearProjectInvalidState(
                f"Invalid state: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
