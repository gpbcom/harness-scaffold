from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.id.exception import (
    SESpecIdInvalidDigits,
    SESpecIdInvalidNumber,
    SESpecIdInvalidOwner,
    SESpecIdInvalidPrefix,
)


class SpecId(BaseModel):
    """One specification ID, such as ``BR-F4-08`` or ``D25``.

    Attributes:
        PREFIX_PATTERN (ClassVar[str]): The pattern of a prefix.
        OWNER_PATTERN (ClassVar[str]): The pattern of an owner, a capability or a technical capability.
        NUMBER_MIN (ClassVar[int]): The smallest number.
        DIGITS_MIN (ClassVar[int]): The smallest width of the number.
        DIGITS_MAX (ClassVar[int]): The largest width of the number.
        SEPARATOR (ClassVar[str]): The separator of the parts of the text.
        prefix (str): The prefix, such as ``BR``.
        owner (Optional[str]): The owner, such as ``F4``, or ``None``.
        number (int): The number.
        digits (int): The minimum width of the number in the text.
    """

    PREFIX_PATTERN: ClassVar[str] = r"^[A-Z]+$"
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"
    NUMBER_MIN: ClassVar[int] = 1
    DIGITS_MIN: ClassVar[int] = 1
    DIGITS_MAX: ClassVar[int] = 4
    SEPARATOR: ClassVar[str] = "-"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    prefix: str = Field(description="The prefix.")
    owner: Optional[str] = Field(default=None, description="The owner, a capability or a technical capability.")
    number: int = Field(description="The number.")
    digits: int = Field(default=2, description="The minimum width of the number in the text.")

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

    @field_validator("prefix", mode="before")
    def validate_prefix(cls, value: JsonValue) -> str:
        """Check that ``prefix`` is an upper-case word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped prefix.

        Raises:
            SESpecIdInvalidPrefix: If the value is no string or does not match ``PREFIX_PATTERN``.
        """
        text = cls._matching(cls, value, cls.PREFIX_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecIdInvalidPrefix(f"Invalid prefix: {value!r}.", "Must be an upper-case word.")
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> Optional[str]:
        """Check that ``owner`` is a capability or a technical capability and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped owner, or ``None``.

        Raises:
            SESpecIdInvalidOwner: If the value is no string or does not match ``OWNER_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.OWNER_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecIdInvalidOwner(
                f"Invalid owner: {value!r}.",
                "Must be F followed by a number without a leading zero, or T followed by two digits.",
            )
        return text

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that ``number`` is an integer of at least ``NUMBER_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SESpecIdInvalidNumber: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SESpecIdInvalidNumber(
                f"Invalid number: {value!r}.", f"Must be an integer of at least {cls.NUMBER_MIN}."
            )
        return value

    @field_validator("digits", mode="before")
    def validate_digits(cls, value: JsonValue) -> int:
        """Check that ``digits`` is an integer in range.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The width, ``2`` when the value is ``None``.

        Raises:
            SESpecIdInvalidDigits: If the value is no integer, is a bool or is out of range.
        """
        if value is None:
            return 2
        if isinstance(value, bool) or not isinstance(value, int) or not cls.DIGITS_MIN <= value <= cls.DIGITS_MAX:
            raise SESpecIdInvalidDigits(
                f"Invalid digits: {value!r}.",
                f"Must be an integer in [{cls.DIGITS_MIN}, {cls.DIGITS_MAX}].",
            )
        return value

    @property
    def text(self) -> str:
        """The ID as written, the parts joined with dashes.

        Returns:
            str: The prefix, the owner when there is one, and the zero-padded number. Without an owner, the prefix and
            the number are joined without a dash, as in ``D25``.
        """
        number = str(self.number).zfill(self.digits)
        if self.owner is None:
            return f"{self.prefix}{number}"
        return self.SEPARATOR.join([self.prefix, self.owner, number])

    @property
    def slug(self) -> str:
        """The ID in lower case, as used in a file name.

        Returns:
            str: The text, lower-cased.
        """
        return self.text.lower()
