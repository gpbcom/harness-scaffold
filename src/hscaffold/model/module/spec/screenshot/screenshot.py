from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.screenshot.exception import (
    SEScreenshotInvalidDevice,
    SEScreenshotInvalidInterface,
    SEScreenshotInvalidMockup,
    SEScreenshotInvalidOrigin,
    SEScreenshotInvalidPath,
    SEScreenshotInvalidPersona,
    SEScreenshotInvalidScreen,
    SEScreenshotInvalidSources,
    SEScreenshotInvalidState,
    SEScreenshotInvalidTheme,
)


class Screenshot(BaseModel):
    """One PNG to take.

    Attributes:
        SOURCES_PATTERN (ClassVar[str]): The pattern of the digest of the sources.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        path (str): The relative path of the PNG file.
        origin (CaptureOrigin): What is photographed.
        screen (str): The screen ID.
        state (str): The name of the state.
        persona (Optional[str]): The persona, or ``None``.
        interface (str): The interface the screen belongs to.
        device (str): The device.
        theme (str): The theme.
        mockup (str): The relative path of the mock-up file.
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
    origin: CaptureOrigin = Field(description="What is photographed.")
    screen: str = Field(description="The screen ID.")
    state: str = Field(description="The name of the state.")
    persona: Optional[str] = Field(default=None, description="The persona.")
    interface: str = Field(description="The interface the screen belongs to.")
    device: str = Field(description="The device.")
    theme: str = Field(description="The theme.")
    mockup: str = Field(description="The relative path of the mock-up file.")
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
            SEScreenshotInvalidPath: If the value is not a relative path ending with .png.
        """
        text = value.strip() if isinstance(value, str) else ""
        absolute = text.startswith("/") or "\\" in text or re.match(cls.DRIVE_PATTERN, text) is not None
        if not text or not text.endswith(".png") or absolute or ".." in text.split("/"):
            raise SEScreenshotInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path ending with .png, with slashes, no leading slash, drive or .. segment.",
            )
        return text

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> CaptureOrigin:
        """Check that ``origin`` is a CaptureOrigin or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CaptureOrigin: The member.

        Raises:
            SEScreenshotInvalidOrigin: If the value is neither a member nor the value of one.
        """
        if isinstance(value, CaptureOrigin):
            return value
        if isinstance(value, str) and value.strip() in set(CaptureOrigin):
            return CaptureOrigin(value.strip())
        raise SEScreenshotInvalidOrigin(
            f"Invalid origin: {value!r}.", f"Must be one of {[member.value for member in CaptureOrigin]}."
        )

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotInvalidScreen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotInvalidState: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenshotInvalidPersona: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidPersona(f"Invalid persona: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotInvalidInterface: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotInvalidDevice: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotInvalidTheme: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("mockup", mode="before")
    def validate_mockup(cls, value: JsonValue) -> str:
        """Check that ``mockup`` is a relative path, with slashes, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEScreenshotInvalidMockup: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        absolute = text.startswith("/") or "\\" in text or re.match(cls.DRIVE_PATTERN, text) is not None
        if not text or absolute or ".." in text.split("/"):
            raise SEScreenshotInvalidMockup(
                f"Invalid mockup: {value!r}.",
                "Must be a relative path, with slashes, no leading slash, drive or .. segment.",
            )
        return text

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> str:
        """Check that ``sources`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEScreenshotInvalidSources: If the value is no string or does not match ``SOURCES_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.match(cls.SOURCES_PATTERN, text) is None:
            raise SEScreenshotInvalidSources(
                f"Invalid sources: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text
