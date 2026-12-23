from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.capture.shot.exception import (
    SEApplicationShotInvalidAccount,
    SEApplicationShotInvalidDevice,
    SEApplicationShotInvalidInterface,
    SEApplicationShotInvalidPath,
    SEApplicationShotInvalidRoute,
    SEApplicationShotInvalidScreen,
    SEApplicationShotInvalidSources,
    SEApplicationShotInvalidState,
    SEApplicationShotInvalidTheme,
)


class ApplicationShot(BaseModel):
    """One PNG to take of the running application.

    Attributes:
        SOURCES_PATTERN (ClassVar[str]): The pattern of the digest of the sources.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        path (str): The relative path of the PNG file.
        screen (str): The name of the screen in the inventory.
        route (str): The route that leads to the screen.
        state (str): The name of the state.
        account (Optional[str]): The name of the test account to sign in with, or ``None``.
        interface (str): The name of the gui interface.
        device (str): The device.
        theme (str): The theme.
        sources (str): The digest of the sources the screenshot comes from.
    """

    SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    path: str = Field(description="The relative path of the PNG file.")
    screen: str = Field(description="The name of the screen in the inventory.")
    route: str = Field(description="The route that leads to the screen.")
    state: str = Field(description="The name of the state.")
    account: Optional[str] = Field(default=None, description="The name of the test account to sign in with.")
    interface: str = Field(description="The name of the gui interface.")
    device: str = Field(description="The device.")
    theme: str = Field(description="The theme.")
    sources: str = Field(description="The digest of the sources.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path ending with .png, with slashes, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEApplicationShotInvalidPath: If the value is not a relative path ending with .png.
        """
        text = value.strip() if isinstance(value, str) else ""
        absolute = text.startswith("/") or "\\" in text or re.match(cls.DRIVE_PATTERN, text) is not None
        if not text.endswith(".png") or absolute or ".." in text.split("/"):
            raise SEApplicationShotInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path ending with .png, with slashes, no leading slash, drive or .. segment.",
            )
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidScreen: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` is a route that starts with / and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidRoute: If the value is not a route that starts with /.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text.startswith("/"):
            raise SEApplicationShotInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidState: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> Optional[str]:
        """Check that ``account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEApplicationShotInvalidAccount: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidInterface: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidDevice: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotInvalidTheme: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> str:
        """Check that ``sources`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEApplicationShotInvalidSources: If the value is no string or does not match ``SOURCES_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.match(cls.SOURCES_PATTERN, text) is None:
            raise SEApplicationShotInvalidSources(
                f"Invalid sources: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text
