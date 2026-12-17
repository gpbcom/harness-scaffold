from __future__ import annotations

# Standard library imports
import re

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.enforcer.pattern.enums import PatternPresence, PatternTarget
from hscaffold.model.module.rule.enforcer.pattern.exception import (
    SEEnforcerPatternInvalidExpression,
    SEEnforcerPatternInvalidPresence,
    SEEnforcerPatternInvalidTarget,
)


class EnforcerPattern(BaseModel):
    """A text or path pattern that must not, or must, appear.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        expression (str): A Python regular expression, kept as given.
        presence (PatternPresence): Whether the pattern must not, or must, appear.
        target (PatternTarget): Whether the pattern is searched in the text or in the path.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    expression: str = Field(description="A Python regular expression, kept as given.")
    presence: PatternPresence = Field(
        default=PatternPresence.FORBIDDEN, description="Whether the pattern must not, or must, appear."
    )
    target: PatternTarget = Field(
        default=PatternTarget.TEXT, description="Whether the pattern is searched in the text or in the path."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("expression", mode="before")
    def validate_expression(cls, value: JsonValue) -> str:
        """Check that ``expression`` is a non-blank regular expression.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The expression, as given.

        Raises:
            SEEnforcerPatternInvalidExpression: If the value is no string, is blank or does not compile.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEEnforcerPatternInvalidExpression(
                f"Invalid expression: {value!r}.", "Must be a non-blank regular expression."
            )
        try:
            re.compile(value)
        except re.error as error:
            raise SEEnforcerPatternInvalidExpression(
                f"Invalid expression: {value!r}.", f"Must compile as a regular expression: {error}."
            ) from error
        return value

    @field_validator("presence", mode="before")
    def validate_presence(cls, value: JsonValue) -> PatternPresence:
        """Check that ``presence`` is a presence or its value, None giving the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PatternPresence: The presence.

        Raises:
            SEEnforcerPatternInvalidPresence: If the value is no presence.
        """
        if value is None:
            return PatternPresence.FORBIDDEN
        if isinstance(value, PatternPresence):
            return value
        allowed = [item.value for item in PatternPresence]
        if isinstance(value, str) and value in allowed:
            return PatternPresence(value)
        raise SEEnforcerPatternInvalidPresence(f"Invalid presence: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> PatternTarget:
        """Check that ``target`` is a target or its value, None giving the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PatternTarget: The target.

        Raises:
            SEEnforcerPatternInvalidTarget: If the value is no target.
        """
        if value is None:
            return PatternTarget.TEXT
        if isinstance(value, PatternTarget):
            return value
        allowed = [item.value for item in PatternTarget]
        if isinstance(value, str) and value in allowed:
            return PatternTarget(value)
        raise SEEnforcerPatternInvalidTarget(f"Invalid target: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    def flags(self, relative_path: str, text: str) -> bool:
        """Tell whether a file breaks the rule.

        Args:
            relative_path (str): The file's path, relative to the repository.
            text (str): The file's text.

        Returns:
            bool: ``True`` for a match when forbidden, and for no match when required.
        """
        subject = relative_path if self.target is PatternTarget.PATH else text
        found = re.search(self.expression, subject, re.MULTILINE) is not None
        match self.presence:
            case PatternPresence.FORBIDDEN:
                return found
            case PatternPresence.REQUIRED:
                return not found
