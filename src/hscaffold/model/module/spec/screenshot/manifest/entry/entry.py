from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.screenshot.manifest.entry.exception import (
    SEScreenshotEntryInvalidBrowser,
    SEScreenshotEntryInvalidDevice,
    SEScreenshotEntryInvalidDigest,
    SEScreenshotEntryInvalidHeightPx,
    SEScreenshotEntryInvalidPath,
    SEScreenshotEntryInvalidPersona,
    SEScreenshotEntryInvalidScreen,
    SEScreenshotEntryInvalidSources,
    SEScreenshotEntryInvalidState,
    SEScreenshotEntryInvalidSystem,
    SEScreenshotEntryInvalidTheme,
    SEScreenshotEntryInvalidWidthPx,
)


class ScreenshotEntry(BaseModel):
    """One row of ``gui-manifest.json``.

    Attributes:
        SOURCES_PATTERN (ClassVar[str]): The pattern of the digest of the sources.
        DIGEST_PATTERN (ClassVar[str]): The pattern of the digest of the PNG file.
        WIDTH_PX_MIN (ClassVar[int]): The least value of ``width_px``.
        HEIGHT_PX_MIN (ClassVar[int]): The least value of ``height_px``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        path (str): The relative path of the PNG file.
        screen (str): The screen ID.
        state (str): The name of the state.
        persona (Optional[str]): The persona, or ``None``.
        device (str): The device.
        theme (str): The theme.
        sources (str): The digest of the sources the screenshot comes from.
        width_px (int): The width of the image, in pixels.
        height_px (int): The height of the image, in pixels.
        digest (str): The digest of the PNG file.
        browser (str): The browser that took the screenshot.
        system (str): The system the screenshot was taken on.
    """

    SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    WIDTH_PX_MIN: ClassVar[int] = 1
    HEIGHT_PX_MIN: ClassVar[int] = 1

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
    sources: str = Field(description="The digest of the sources.")
    width_px: int = Field(description="The width of the image, in pixels.")
    height_px: int = Field(description="The height of the image, in pixels.")
    digest: str = Field(description="The digest of the PNG file.")
    browser: str = Field(description="The browser that took the screenshot.")
    system: str = Field(description="The system the screenshot was taken on.")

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
            SEScreenshotEntryInvalidPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidScreen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidState: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEScreenshotEntryInvalidPersona: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidPersona(f"Invalid persona: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidDevice: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidTheme: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> str:
        """Check that ``sources`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEScreenshotEntryInvalidSources: If the value is no string or does not match ``SOURCES_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.match(cls.SOURCES_PATTERN, text) is None:
            raise SEScreenshotEntryInvalidSources(
                f"Invalid sources: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text

    @field_validator("width_px", mode="before")
    def validate_width_px(cls, value: JsonValue) -> int:
        """Check that ``width_px`` is a whole number of at least ``WIDTH_PX_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEScreenshotEntryInvalidWidthPx: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WIDTH_PX_MIN:
            raise SEScreenshotEntryInvalidWidthPx(
                f"Invalid width_px: {value!r}.", f"Must be a whole number of at least {cls.WIDTH_PX_MIN}."
            )
        return value

    @field_validator("height_px", mode="before")
    def validate_height_px(cls, value: JsonValue) -> int:
        """Check that ``height_px`` is a whole number of at least ``HEIGHT_PX_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEScreenshotEntryInvalidHeightPx: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.HEIGHT_PX_MIN:
            raise SEScreenshotEntryInvalidHeightPx(
                f"Invalid height_px: {value!r}.", f"Must be a whole number of at least {cls.HEIGHT_PX_MIN}."
            )
        return value

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEScreenshotEntryInvalidDigest: If the value is no string or does not match ``DIGEST_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.match(cls.DIGEST_PATTERN, text) is None:
            raise SEScreenshotEntryInvalidDigest(
                f"Invalid digest: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text

    @field_validator("browser", mode="before")
    def validate_browser(cls, value: JsonValue) -> str:
        """Check that ``browser`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidBrowser: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidBrowser(f"Invalid browser: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("system", mode="before")
    def validate_system(cls, value: JsonValue) -> str:
        """Check that ``system`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEScreenshotEntryInvalidSystem: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScreenshotEntryInvalidSystem(f"Invalid system: {value!r}.", "Must be a non-empty string.")
        return text
