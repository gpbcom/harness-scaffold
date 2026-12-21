from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.exception import (
    SEMockupInvalidDevice,
    SEMockupInvalidGeneratedBy,
    SEMockupInvalidInterface,
    SEMockupInvalidPath,
    SEMockupInvalidPersona,
    SEMockupInvalidScreen,
    SEMockupInvalidSources,
    SEMockupInvalidState,
)


class Mockup(BaseModel):
    """One mock-up to draw.

    Attributes:
        SCREEN_PATTERN (ClassVar[str]): The pattern of a screen ID.
        WORD_PATTERN (ClassVar[str]): The pattern of a state, an interface or a device.
        PERSONA_PATTERN (ClassVar[str]): The pattern of a persona ID.
        SOURCES_PATTERN (ClassVar[str]): The pattern of the digest of the sources.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        path (str): The relative path of the HTML file.
        screen (str): The screen ID.
        state (str): The name of the state.
        interface (str): The interface the screen belongs to.
        device (str): The device the mock-up is drawn for.
        persona (Optional[str]): The persona the mock-up is drawn for, or ``None``.
        sources (str): The digest of the sources the mock-up was drawn from.
        generated_by (str): What generated the mock-up.
    """

    SCREEN_PATTERN: ClassVar[str] = r"^S-F[1-9][0-9]*-[0-9]{2,}$"
    WORD_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    PERSONA_PATTERN: ClassVar[str] = r"^U[0-9]+$"
    SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The relative path of the HTML file.")
    screen: str = Field(description="The screen ID.")
    state: str = Field(description="The name of the state.")
    interface: str = Field(description="The interface the screen belongs to.")
    device: str = Field(description="The device the mock-up is drawn for.")
    persona: Optional[str] = Field(default=None, description="The persona the mock-up is drawn for.")
    sources: str = Field(description="The digest of the sources.")
    generated_by: str = Field(description="What generated the mock-up.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _matching(self, value: JsonValue, pattern: str) -> Optional[str]:
        """Strip a string and refuse one that does not match a pattern.

        Args:
            value (JsonValue): The raw input.
            pattern (str): The pattern the stripped string must match.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or does not match.
        """
        if not isinstance(value, str):
            return None
        text = value.strip()
        return text if re.match(pattern, text) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path of an HTML file and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEMockupInvalidPath: If the value is not a relative path ending with ``.html``.
        """
        text = value.strip() if isinstance(value, str) else ""
        absolute = text.startswith("/") or "\\" in text or re.match(cls.DRIVE_PATTERN, text) is not None
        if not text.endswith(".html") or absolute or ".." in text.split("/"):
            raise SEMockupInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path ending with .html, with slashes, no leading slash, drive or .. segment.",
            )
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a screen ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped screen ID.

        Raises:
            SEMockupInvalidScreen: If the value is no string or does not match ``SCREEN_PATTERN``.
        """
        text = cls._matching(cls, value, cls.SCREEN_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidScreen(f"Invalid screen: {value!r}.", "Must be a screen ID such as S-F6-01.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped state.

        Raises:
            SEMockupInvalidState: If the value is no string or does not match ``WORD_PATTERN``.
        """
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidState(f"Invalid state: {value!r}.", "Must be letters, digits and dashes only.")
        return text

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped interface.

        Raises:
            SEMockupInvalidInterface: If the value is no string or does not match ``WORD_PATTERN``.
        """
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidInterface(f"Invalid interface: {value!r}.", "Must be letters, digits and dashes only.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped device.

        Raises:
            SEMockupInvalidDevice: If the value is no string or does not match ``WORD_PATTERN``.
        """
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidDevice(f"Invalid device: {value!r}.", "Must be letters, digits and dashes only.")
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a persona ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped persona ID, or ``None``.

        Raises:
            SEMockupInvalidPersona: If the value is no string or does not match ``PERSONA_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.PERSONA_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidPersona(f"Invalid persona: {value!r}.", "Must be a persona ID such as U1.")
        return text

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> str:
        """Check that ``sources`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEMockupInvalidSources: If the value is no string or does not match ``SOURCES_PATTERN``.
        """
        text = cls._matching(cls, value, cls.SOURCES_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEMockupInvalidSources(
                f"Invalid sources: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text

    @field_validator("generated_by", mode="before")
    def validate_generated_by(cls, value: JsonValue) -> str:
        """Check that ``generated_by`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMockupInvalidGeneratedBy: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupInvalidGeneratedBy(f"Invalid generated_by: {value!r}.", "Must be a non-empty string.")
        return text
