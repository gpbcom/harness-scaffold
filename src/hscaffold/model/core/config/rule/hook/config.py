from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.rule.hook.exception import (
    SERuleHooksConfigInvalidCheck,
    SERuleHooksConfigInvalidFixRounds,
    SERuleHooksConfigInvalidFormat,
)


class RuleHooksConfig(HarnessSection):
    """The ``rules.hooks`` section of harness.yaml, which says what the hooks do after an edit.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``rules.hooks``.
        FIX_ROUNDS_MIN (ClassVar[int]): The least value of ``fix_rounds``.
        FIX_ROUNDS_MAX (ClassVar[int]): The greatest value of ``fix_rounds``.
        format (bool): Whether a hook formats each edited file.
        check (bool): Whether a hook checks the touched parts before hand-back.
        fix_rounds (int): The most rounds a worker is sent back to fix a failed check, under the key
            ``max-fix-rounds``.
    """

    SECTION: ClassVar[str] = "rules.hooks"
    FIX_ROUNDS_MIN: ClassVar[int] = 0
    FIX_ROUNDS_MAX: ClassVar[int] = 10

    format: bool = Field(default=True, description="Whether a hook formats each edited file.")
    check: bool = Field(default=True, description="Whether a hook checks the touched parts.")
    fix_rounds: int = Field(
        default=2, alias="max-fix-rounds", description="The most rounds a worker is sent back to fix a check."
    )

    @field_validator("format", mode="before")
    def validate_format(cls, value: JsonValue) -> JsonValue:
        """Check that ``format`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: The boolean, or the default for ``None``.

        Raises:
            SERuleHooksConfigInvalidFormat: If the value is not a boolean.
        """
        if value is None:
            return cls.model_fields["format"].default
        if isinstance(value, bool):
            return value
        raise SERuleHooksConfigInvalidFormat(f"Invalid format: {value!r}.", "Give true or false.")

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> JsonValue:
        """Check that ``check`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: The boolean, or the default for ``None``.

        Raises:
            SERuleHooksConfigInvalidCheck: If the value is not a boolean.
        """
        if value is None:
            return cls.model_fields["check"].default
        if isinstance(value, bool):
            return value
        raise SERuleHooksConfigInvalidCheck(f"Invalid check: {value!r}.", "Give true or false.")

    @field_validator("fix_rounds", mode="before")
    def validate_max_fix_rounds(cls, value: JsonValue) -> JsonValue:
        """Check that the fix rounds are an integer within their bounds, and give ``None`` the default.

        Args:
            value (JsonValue): The raw number of rounds.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SERuleHooksConfigInvalidFixRounds: If the value is not an integer within its bounds.
        """
        if value is None:
            return cls.model_fields["fix_rounds"].default
        if isinstance(value, int) and not isinstance(value, bool) and cls.FIX_ROUNDS_MIN <= value <= cls.FIX_ROUNDS_MAX:
            return value
        raise SERuleHooksConfigInvalidFixRounds(
            f"Invalid max-fix-rounds: {value!r}.",
            f"Give a whole number from {cls.FIX_ROUNDS_MIN} to {cls.FIX_ROUNDS_MAX}.",
        )
