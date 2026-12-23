from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.exception import (
    SEFreshnessFindingInvalidCheck,
    SEFreshnessFindingInvalidDevice,
    SEFreshnessFindingInvalidHint,
    SEFreshnessFindingInvalidMessage,
    SEFreshnessFindingInvalidPath,
    SEFreshnessFindingInvalidPersona,
    SEFreshnessFindingInvalidProblem,
    SEFreshnessFindingInvalidScreen,
    SEFreshnessFindingInvalidState,
    SEFreshnessFindingInvalidStatus,
    SEFreshnessFindingInvalidTheme,
)


class FreshnessFinding(BaseModel):
    """One finding of the freshness report of the screens (S-F10-01).

    Attributes:
        SCREEN_PATTERN (ClassVar[str]): The pattern of a screen ID.
        WORD_PATTERN (ClassVar[str]): The pattern of a state, a device or a theme.
        PERSONA_PATTERN (ClassVar[str]): The pattern of a persona ID.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        status (FreshnessStatus): Whether the finding fails the check or is a note.
        check (FreshnessCheck): The check that made the finding.
        problem (FreshnessProblem): What is wrong.
        message (str): The finding in words.
        screen (Optional[str]): The screen ID, or ``None``.
        state (Optional[str]): The name of the state, or ``None``.
        persona (Optional[str]): The persona ID, or ``None``.
        device (Optional[str]): The device, or ``None``.
        theme (Optional[str]): The theme, or ``None``.
        path (Optional[str]): The relative path of the file concerned, or ``None``.
        hint (Optional[str]): What to do about the finding, or ``None``.
    """

    SCREEN_PATTERN: ClassVar[str] = r"^S-F[1-9][0-9]*-[0-9]{2,}$"
    WORD_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    PERSONA_PATTERN: ClassVar[str] = r"^U[0-9]+$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True)

    status: FreshnessStatus = Field(description="Whether the finding fails the check or is a note.")
    check: FreshnessCheck = Field(description="The check that made the finding.")
    problem: FreshnessProblem = Field(description="What is wrong.")
    message: str = Field(description="The finding in words.")
    screen: Optional[str] = Field(default=None, description="The screen ID.")
    state: Optional[str] = Field(default=None, description="The name of the state.")
    persona: Optional[str] = Field(default=None, description="The persona ID.")
    device: Optional[str] = Field(default=None, description="The device.")
    theme: Optional[str] = Field(default=None, description="The theme.")
    path: Optional[str] = Field(default=None, description="The relative path of the file concerned.")
    hint: Optional[str] = Field(default=None, description="What to do about the finding.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, value: JsonValue) -> Optional[str]:
        """Strip a string and refuse an empty one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or is empty.
        """
        if not isinstance(value, str):
            return None
        return value.strip() or None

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

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> FreshnessStatus:
        """Check that ``status`` is a member of ``FreshnessStatus`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FreshnessStatus: The member.

        Raises:
            SEFreshnessFindingInvalidStatus: If the value is no member of ``FreshnessStatus`` nor its value.
        """
        if not isinstance(value, str) or value not in list(FreshnessStatus):
            raise SEFreshnessFindingInvalidStatus(f"Invalid status: {value!r}.", "Must be a value of FreshnessStatus.")
        return FreshnessStatus(value)

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> FreshnessCheck:
        """Check that ``check`` is a member of ``FreshnessCheck`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FreshnessCheck: The member.

        Raises:
            SEFreshnessFindingInvalidCheck: If the value is no member of ``FreshnessCheck`` nor its value.
        """
        if not isinstance(value, str) or value not in list(FreshnessCheck):
            raise SEFreshnessFindingInvalidCheck(f"Invalid check: {value!r}.", "Must be a value of FreshnessCheck.")
        return FreshnessCheck(value)

    @field_validator("problem", mode="before")
    def validate_problem(cls, value: JsonValue) -> FreshnessProblem:
        """Check that ``problem`` is a member of ``FreshnessProblem`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FreshnessProblem: The member.

        Raises:
            SEFreshnessFindingInvalidProblem: If the value is no member of ``FreshnessProblem`` nor its value.
        """
        if not isinstance(value, str) or value not in list(FreshnessProblem):
            raise SEFreshnessFindingInvalidProblem(
                f"Invalid problem: {value!r}.", "Must be a value of FreshnessProblem."
            )
        return FreshnessProblem(value)

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that ``message`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFreshnessFindingInvalidMessage: If the value is no string or is empty.
        """
        text = cls._text(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> Optional[str]:
        """Check that ``screen`` is a screen ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidScreen: If the value is no string or does not match ``SCREEN_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.SCREEN_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidScreen(f"Invalid screen: {value!r}.", "Must be a screen ID such as S-F6-01.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> Optional[str]:
        """Check that ``state`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidState: If the value is no string or does not match ``WORD_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidState(
                f"Invalid state: {value!r}.", "Must be letters, digits and dashes only."
            )
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a persona ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidPersona: If the value is no string or does not match ``PERSONA_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.PERSONA_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidPersona(f"Invalid persona: {value!r}.", "Must be a persona ID such as U1.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> Optional[str]:
        """Check that ``device`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidDevice: If the value is no string or does not match ``WORD_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidDevice(
                f"Invalid device: {value!r}.", "Must be letters, digits and dashes only."
            )
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> Optional[str]:
        """Check that ``theme`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidTheme: If the value is no string or does not match ``WORD_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidTheme(
                f"Invalid theme: {value!r}.", "Must be letters, digits and dashes only."
            )
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> Optional[str]:
        """Check that ``path`` is a relative posix path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEFreshnessFindingInvalidPath: If the value is not a relative posix path.
        """
        if value is None:
            return None
        text = cls._text(cls, value)  # type: ignore[call-arg,arg-type]
        absolute = text is not None and (text.startswith("/") or re.match(cls.DRIVE_PATTERN, text) is not None)
        if text is None or absolute or "\\" in text or {".", ".."} & set(text.split("/")):
            raise SEFreshnessFindingInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path with slashes, no leading slash, drive, . or .. segment.",
            )
        return text

    @field_validator("hint", mode="before")
    def validate_hint(cls, value: JsonValue) -> Optional[str]:
        """Check that ``hint`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFreshnessFindingInvalidHint: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = cls._text(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEFreshnessFindingInvalidHint(f"Invalid hint: {value!r}.", "Must be a non-empty string.")
        return text
