from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome
from hscaffold.model.module.spec.screenshot.result.exception import (
    SEScreenshotResultInvalidDevice,
    SEScreenshotResultInvalidMessage,
    SEScreenshotResultInvalidOutcome,
    SEScreenshotResultInvalidPath,
    SEScreenshotResultInvalidPersona,
    SEScreenshotResultInvalidScreen,
    SEScreenshotResultInvalidState,
    SEScreenshotResultInvalidTheme,
)


class ScreenshotResult(BaseModel):
    """What one run did with one screenshot.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        path (str): The relative path of the PNG file.
        screen (str): The screen ID.
        state (str): The name of the state.
        persona (Optional[str]): The persona, or ``None``.
        device (str): The device.
        theme (str): The theme.
        outcome (ScreenshotOutcome): What the run did.
        message (Optional[str]): A message about the outcome, or ``None``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    path: str = Field(description="The relative path of the PNG file.")
    screen: str = Field(description="The screen ID.")
    state: str = Field(description="The name of the state.")
    persona: Optional[str] = Field(default=None, description="The persona.")
    device: str = Field(description="The device.")
    theme: str = Field(description="The theme.")
    outcome: ScreenshotOutcome = Field(description="What the run did.")
    message: Optional[str] = Field(default=None, description="A message about the outcome.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotResultInvalidPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotResultInvalidScreen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotResultInvalidState: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenshotResultInvalidPersona: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidPersona(f"Invalid persona: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotResultInvalidDevice: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotResultInvalidTheme: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> ScreenshotOutcome:
        """Check that ``outcome`` is a ScreenshotOutcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScreenshotOutcome: The member.

        Raises:
            SEScreenshotResultInvalidOutcome: If the value is neither a member nor the value of one.
        """
        if isinstance(value, ScreenshotOutcome):
            return value
        if isinstance(value, str) and value.strip() in set(ScreenshotOutcome):
            return ScreenshotOutcome(value.strip())
        raise SEScreenshotResultInvalidOutcome(
            f"Invalid outcome: {value!r}.", f"Must be one of {[member.value for member in ScreenshotOutcome]}."
        )

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> Optional[str]:
        """Check that ``message`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenshotResultInvalidMessage: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotResultInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty string.")
        return text
