from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel
from hscaffold.model.extension.adapter.pm.linear.state.exception import (
    SELinearStateInvalidId,
    SELinearStateInvalidName,
    SELinearStateInvalidType,
)


class LinearState(LinearModel):
    """One workflow state of a Linear team: ``{ id name type }``.

    Attributes:
        id (str): Linear's id of the state.
        name (str): The name of the state.
        type (str): The type of the state.

    Notes:
        - ``type`` stays a string (``backlog``, ``unstarted``, ``started``, ``completed``, ``canceled``,
          ``triage``...): Linear may add types, and only ``completed`` and ``canceled`` are compared.
        - Node of an issue's ``state`` and of a team's ``states``.
    """

    id: str = Field(description="Linear's id of the state.")
    name: str = Field(description="The name of the state.")
    type: str = Field(description="The type of the state.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearStateInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearStateInvalidId(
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
            SELinearStateInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearStateInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("type", mode="before")
    def validate_type(cls, value: JsonValue) -> str:
        """Check that the type is a non-empty string.

        Args:
            value (JsonValue): The raw type.

        Returns:
            str: The stripped type.

        Raises:
            SELinearStateInvalidType: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearStateInvalidType(
                f"Invalid type: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
