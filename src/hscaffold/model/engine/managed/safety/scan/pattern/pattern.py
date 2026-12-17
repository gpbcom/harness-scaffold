from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanKind
from hscaffold.model.engine.managed.safety.scan.pattern.exception import (
    SESafetyScanPatternInvalidKind,
    SESafetyScanPatternInvalidName,
    SESafetyScanPatternInvalidPattern,
    SESafetyScanPatternInvalidWhat,
)


class SafetyScanPattern(BaseModel):
    """One pattern the safety scan looks for in the lines of a skill or a hook.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The pattern of a name, in kebab-case.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The pattern's name, which a finding carries as its check.
        kind (SafetyScanKind): What a match looks like.
        pattern (str): The Python regular expression searched in each line.
        what (str): A description of what a match looks like.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(default=None, description="The pattern's name, which a finding carries as its check.")  # type: ignore[assignment]
    kind: SafetyScanKind = Field(default=None, description="What a match looks like.")  # type: ignore[assignment]
    pattern: str = Field(default=None, description="The Python regular expression searched in each line.")  # type: ignore[assignment]
    what: str = Field(default=None, description="A description of what a match looks like.")  # type: ignore[assignment]

    ############################
    # Publicly Exposed Methods #
    ############################

    def matches(self, line: str) -> bool:
        """Search the pattern in a line.

        Args:
            line (str): The line to search.

        Returns:
            bool: ``True`` when the pattern matches somewhere in the line.
        """
        return re.search(self.pattern, line) is not None

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` matches ``NAME_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SESafetyScanPatternInvalidName: If the value is no string or does not match.
        """
        if not isinstance(value, str) or not re.match(cls.NAME_PATTERN, value.strip()):
            raise SESafetyScanPatternInvalidName(f"Invalid name: {value!r}.", "Must be in kebab-case.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> SafetyScanKind:
        """Check that ``kind`` is a safety scan kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SafetyScanKind: The kind.

        Raises:
            SESafetyScanPatternInvalidKind: If the value is no safety scan kind.
        """
        if isinstance(value, SafetyScanKind):
            return value
        allowed = [kind.value for kind in SafetyScanKind]
        if isinstance(value, str) and value in allowed:
            return SafetyScanKind(value)
        raise SESafetyScanPatternInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> str:
        """Check that ``pattern`` is a non-empty regular expression and keep it as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The pattern.

        Raises:
            SESafetyScanPatternInvalidPattern: If the value is no string, is empty or does not compile.
        """
        if not isinstance(value, str) or not value:
            raise SESafetyScanPatternInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be a non-empty regular expression."
            )
        try:
            re.compile(value)
        except re.error as error:
            raise SESafetyScanPatternInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be a regular expression that compiles."
            ) from error
        return value

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped description.

        Raises:
            SESafetyScanPatternInvalidWhat: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESafetyScanPatternInvalidWhat(f"Invalid what: {value!r}.", "Must be a non-empty string.")
        return value.strip()
