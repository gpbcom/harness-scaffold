from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.page.enums import SpecPageVariant
from hscaffold.model.module.spec.page.exception import (
    SESpecPageRequestInvalidKind,
    SESpecPageRequestInvalidOwner,
    SESpecPageRequestInvalidTitle,
    SESpecPageRequestInvalidVariant,
)


class SpecPageRequest(BaseModel):
    """One page to create, from the command line or one object of a batch file.

    Attributes:
        LINE_BREAKS (ClassVar[str]): The characters a title never holds.
        kind (str): The code of the kind of page, lower-cased.
        owner (Optional[str]): The owner of the page, upper-cased, or ``None``.
        title (str): The title of the page, on one line.
        variant (Optional[SpecPageVariant]): The variant of the page, or ``None`` for the kind's own template.
    """

    LINE_BREAKS: ClassVar[str] = "\r\n"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    kind: str = Field(description="The code of the kind of page.")
    owner: Optional[str] = Field(default=None, description="The owner of the page.")
    title: str = Field(description="The title of the page.")
    variant: Optional[SpecPageVariant] = Field(
        default=None, description="The variant of the page, or None for the kind's own template."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _stripped(self, value: JsonValue) -> Optional[str]:
        """Strip a string and refuse anything else.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or is empty once stripped.
        """
        if not isinstance(value, str):
            return None
        return value.strip() or None

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> str:
        """Check that ``kind`` is a non-empty string, strip it and lower-case it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The lower-cased kind.

        Raises:
            SESpecPageRequestInvalidKind: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecPageRequestInvalidKind(f"Invalid kind: {value!r}.", "Must be a non-empty string.")
        return text.lower()

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> Optional[str]:
        """Check that ``owner`` is a string, strip it and upper-case it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The upper-cased owner, or ``None`` when the value is ``None`` or empty.

        Raises:
            SESpecPageRequestInvalidOwner: If the value is not a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SESpecPageRequestInvalidOwner(f"Invalid owner: {value!r}.", "Must be a string.")
        text = value.strip()
        return text.upper() if text else None

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SESpecPageRequestInvalidTitle: If the value is no string, is empty or holds a line break.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None or any(character in text for character in cls.LINE_BREAKS):
            raise SESpecPageRequestInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("variant", mode="before")
    def validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]:
        """Check that ``variant`` is a known variant, given as a member or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[SpecPageVariant]: The variant, or ``None`` when the value is ``None``.

        Raises:
            SESpecPageRequestInvalidVariant: If the value is no known variant.
        """
        if value is None:
            return None
        accepted = ", ".join(member.value for member in SpecPageVariant)
        if not isinstance(value, str):
            raise SESpecPageRequestInvalidVariant(f"Invalid variant: {value!r}.", f"Must be one of: {accepted}.")
        try:
            return SpecPageVariant(value.strip())
        except ValueError as error:
            raise SESpecPageRequestInvalidVariant(
                f"Invalid variant: {value!r}.", f"Must be one of: {accepted}."
            ) from error
