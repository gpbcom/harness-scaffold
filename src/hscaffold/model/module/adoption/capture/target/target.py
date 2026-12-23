from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.capture.target.exception import (
    SEApplicationTargetInvalidAccount,
    SEApplicationTargetInvalidInterface,
    SEApplicationTargetInvalidRoute,
    SEApplicationTargetInvalidScreen,
    SEApplicationTargetInvalidState,
)


class ApplicationTarget(BaseModel):
    """One screen and state of the running application to photograph.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        screen (str): The name of the screen in the inventory.
        route (str): The route that leads to the screen.
        state (str): The name of the state.
        account (Optional[str]): The name of the test account to sign in with, or ``None``.
        interface (str): The name of the gui interface.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    screen: str = Field(description="The name of the screen in the inventory.")
    route: str = Field(description="The route that leads to the screen.")
    state: str = Field(description="The name of the state.")
    account: Optional[str] = Field(default=None, description="The name of the test account to sign in with.")
    interface: str = Field(description="The name of the gui interface.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationTargetInvalidScreen: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationTargetInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` is a route that starts with / and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationTargetInvalidRoute: If the value is not a route that starts with /.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text.startswith("/"):
            raise SEApplicationTargetInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationTargetInvalidState: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationTargetInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> Optional[str]:
        """Check that ``account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEApplicationTargetInvalidAccount: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationTargetInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationTargetInvalidInterface: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationTargetInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return text
