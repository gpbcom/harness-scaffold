from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.connection import LinearConnection
from hscaffold.model.extension.adapter.pm.linear.label.holder.holder import LinearLabelHolder
from hscaffold.model.extension.adapter.pm.linear.state.state import LinearState
from hscaffold.model.extension.adapter.pm.linear.team.exception import (
    SELinearTeamInvalidId,
    SELinearTeamInvalidKey,
    SELinearTeamInvalidName,
    SELinearTeamInvalidStates,
)


class LinearTeam(LinearLabelHolder):
    """One Linear team as ``Team`` selects it: ``{ id key name states { nodes } labels { nodes pageInfo } }``.

    Attributes:
        id (str): Linear's id of the team.
        key (str): The key of the team.
        name (str): The name of the team.
        states (LinearConnection[LinearState]): The workflow states of the team.

    Notes:
        Inherits ``labels`` (``LinearPage[LinearLabel]``) and ``validate_labels`` from ``LinearLabelHolder``.
    """

    id: str = Field(description="Linear's id of the team.")
    key: str = Field(description="The key of the team.")
    name: str = Field(description="The name of the team.")
    states: LinearConnection[LinearState] = Field(description="The workflow states of the team.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearTeamInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearTeamInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that the key is a non-empty string.

        Args:
            value (JsonValue): The raw key.

        Returns:
            str: The stripped key.

        Raises:
            SELinearTeamInvalidKey: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearTeamInvalidKey(
                f"Invalid key: {value!r}.",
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
            SELinearTeamInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearTeamInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("states", mode="before")
    def validate_states(cls, value: JsonValue) -> LinearConnection[LinearState]:
        """Check that the states is a ``LinearConnection[LinearState]`` or its mapping.

        Args:
            value (JsonValue): The raw states.

        Returns:
            LinearConnection[LinearState]: The states.

        Raises:
            SELinearTeamInvalidStates: If the value is neither a ``LinearConnection[LinearState]`` nor a mapping.
        """
        connection: Type[LinearConnection[LinearState]] = LinearConnection[LinearState]
        if isinstance(value, connection):
            return value
        if isinstance(value, dict):
            return LinearConnection[LinearState].model_validate(value)
        raise SELinearTeamInvalidStates(
            f"Invalid states: {value!r}.",
            "Must be a connection of states.",
        )
