from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.screen.miss.exception import (
    SEScreenMissInvalidAccount,
    SEScreenMissInvalidCause,
    SEScreenMissInvalidInterface,
    SEScreenMissInvalidRoute,
    SEScreenMissInvalidState,
)


class ScreenMiss(BaseModel):
    """One screen or state that was not reached, with its cause.

    Attributes:
        interface (str): The name of the interface.
        route (str): The route of the screen, starting with ``/``.
        state (Optional[str]): The state not reached, ``None`` when the whole screen was not reached.
        account (Optional[str]): The test account used, ``None`` when none was.
        cause (str): Why it was not reached.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    interface: str = Field(description="The name of the interface.")
    route: str = Field(description="The route of the screen, starting with /.")
    state: Optional[str] = Field(default=None, description="The state not reached, None for the whole screen.")
    account: Optional[str] = Field(default=None, description="The test account used.")
    cause: str = Field(description="Why it was not reached.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenMissInvalidInterface: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScreenMissInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` starts with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped route.

        Raises:
            SEScreenMissInvalidRoute: If the value is not a string starting with ``/``.
        """
        if not isinstance(value, str) or not value.strip().startswith("/"):
            raise SEScreenMissInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``state`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenMissInvalidState: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEScreenMissInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``account`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenMissInvalidAccount: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEScreenMissInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("cause", mode="before")
    def validate_cause(cls, value: JsonValue) -> str:
        """Check that ``cause`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenMissInvalidCause: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScreenMissInvalidCause(f"Invalid cause: {value!r}.", "Must be a non-empty string.")
        return value.strip()
