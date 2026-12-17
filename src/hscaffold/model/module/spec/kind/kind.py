from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.exception import (
    SESpecKindInvalidCode,
    SESpecKindInvalidDigits,
    SESpecKindInvalidFolder,
    SESpecKindInvalidIcon,
    SESpecKindInvalidOwner,
    SESpecKindInvalidPrefix,
    SESpecKindInvalidSection,
    SESpecKindInvalidTemplate,
)


class SpecKind(BaseModel):
    """One kind of page of the catalogue ``kinds.yaml``.

    Attributes:
        CODE_PATTERN (ClassVar[str]): The pattern of a kind code.
        PREFIX_PATTERN (ClassVar[str]): The pattern of an ID prefix.
        TEMPLATE_PATTERN (ClassVar[str]): The pattern of a template id and of a folder name, in kebab-case.
        DIGITS_MIN (ClassVar[int]): The smallest width of the number.
        DIGITS_MAX (ClassVar[int]): The largest width of the number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        code (str): The code of the kind, such as ``br``.
        prefix (str): The prefix of the IDs of the kind, such as ``BR``.
        template (str): The id of the template of the kind, such as ``business-rule``.
        icon (str): The icon of the kind.
        section (str): The section folder, relative to the specifications folder.
        folder (Optional[str]): The folder below the owner folder, ``None`` when the pages sit in the section folder.
        owner (SpecOwnerKind): The kind of owner folder of the pages.
        digits (int): The minimum width of the number of an ID.
    """

    CODE_PATTERN: ClassVar[str] = r"^[a-z]+$"
    PREFIX_PATTERN: ClassVar[str] = r"^[A-Z]+$"
    TEMPLATE_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    DIGITS_MIN: ClassVar[int] = 1
    DIGITS_MAX: ClassVar[int] = 4
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    code: str = Field(description="The code of the kind.")
    prefix: str = Field(description="The prefix of the IDs of the kind.")
    template: str = Field(description="The id of the template of the kind.")
    icon: str = Field(description="The icon of the kind.")
    section: str = Field(description="The section folder, relative to the specifications folder.")
    folder: Optional[str] = Field(default=None, description="The folder below the owner folder.")
    owner: SpecOwnerKind = Field(description="The kind of owner folder of the pages.")
    digits: int = Field(default=2, description="The minimum width of the number of an ID.")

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

    def _matching(self, value: JsonValue, pattern: str) -> Optional[str]:
        """Strip a string and refuse one that does not match a pattern.

        Args:
            value (JsonValue): The raw input.
            pattern (str): The pattern the stripped string must match.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or does not match.
        """
        text = self._stripped(self, value)  # type: ignore[call-arg,arg-type]
        if text is None or not re.match(pattern, text):
            return None
        return text

    def _relative(self, value: JsonValue) -> Optional[str]:
        """Strip a path and refuse any that is not relative or that leaves its folder.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None`` when it is no string, is empty, holds a backslash, is
                absolute, starts with a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        text = self._stripped(self, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            return None
        if "\\" in text or text.startswith(self.PATH_SEPARATOR) or re.match(self.DRIVE_PATTERN, text):
            return None
        if any(segment in ("", ".", "..") for segment in text.split(self.PATH_SEPARATOR)):
            return None
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("code", mode="before")
    def validate_code(cls, value: JsonValue) -> str:
        """Check that ``code`` is a lower-case word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped code.

        Raises:
            SESpecKindInvalidCode: If the value is no string or does not match ``CODE_PATTERN``.
        """
        text = cls._matching(cls, value, cls.CODE_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidCode(f"Invalid code: {value!r}.", "Must be a lower-case word.")
        return text

    @field_validator("prefix", mode="before")
    def validate_prefix(cls, value: JsonValue) -> str:
        """Check that ``prefix`` is an upper-case word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped prefix.

        Raises:
            SESpecKindInvalidPrefix: If the value is no string or does not match ``PREFIX_PATTERN``.
        """
        text = cls._matching(cls, value, cls.PREFIX_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidPrefix(f"Invalid prefix: {value!r}.", "Must be an upper-case word.")
        return text

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that ``template`` is a kebab-case id and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped template id.

        Raises:
            SESpecKindInvalidTemplate: If the value is no string or does not match ``TEMPLATE_PATTERN``.
        """
        text = cls._matching(cls, value, cls.TEMPLATE_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidTemplate(f"Invalid template: {value!r}.", "Must be a lower-case kebab-case string.")
        return text

    @field_validator("icon", mode="before")
    def validate_icon(cls, value: JsonValue) -> str:
        """Check that ``icon`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped icon.

        Raises:
            SESpecKindInvalidIcon: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidIcon(f"Invalid icon: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("section", mode="before")
    def validate_section(cls, value: JsonValue) -> str:
        """Check that ``section`` is a relative path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecKindInvalidSection: If the value is not a relative path.
        """
        text = cls._relative(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidSection(
                f"Invalid section: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the specifications folder.",
            )
        return text

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> Optional[str]:
        """Check that ``folder`` is a kebab-case folder name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped folder name, or ``None``.

        Raises:
            SESpecKindInvalidFolder: If the value is no string or does not match ``TEMPLATE_PATTERN``.
        """
        if value is None:
            return None
        text = cls._matching(cls, value, cls.TEMPLATE_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecKindInvalidFolder(
                f"Invalid folder: {value!r}.", "Must be one lower-case kebab-case folder name."
            )
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> SpecOwnerKind:
        """Check that ``owner`` is a kind of owner or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecOwnerKind: The owner kind.

        Raises:
            SESpecKindInvalidOwner: If the value is no owner kind.
        """
        if isinstance(value, SpecOwnerKind):
            return value
        allowed = [owner.value for owner in SpecOwnerKind]
        text = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecOwnerKind(text)
        raise SESpecKindInvalidOwner(f"Invalid owner: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("digits", mode="before")
    def validate_digits(cls, value: JsonValue) -> int:
        """Check that ``digits`` is an integer in range.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The width, ``2`` when the value is ``None``.

        Raises:
            SESpecKindInvalidDigits: If the value is no integer, is a bool or is out of range.
        """
        if value is None:
            return 2
        if isinstance(value, bool) or not isinstance(value, int) or not cls.DIGITS_MIN <= value <= cls.DIGITS_MAX:
            raise SESpecKindInvalidDigits(
                f"Invalid digits: {value!r}.",
                f"Must be an integer in [{cls.DIGITS_MIN}, {cls.DIGITS_MAX}].",
            )
        return value

    @model_validator(mode="after")
    def validate_owner_folder(self) -> SpecKind:  # noqa: N804
        """Check that the folder agrees with the owner.

        Returns:
            SpecKind: The model itself.

        Raises:
            SESpecKindInvalidFolder: If an owner needs a folder and there is none, or there is none to have.
        """
        if self.owner is SpecOwnerKind.NONE and self.folder is not None:
            raise SESpecKindInvalidFolder(f"Invalid folder: {self.folder!r}.", "Must be None when the owner is none.")
        if self.owner is not SpecOwnerKind.NONE and self.folder is None:
            raise SESpecKindInvalidFolder(
                f"Invalid folder: {self.folder!r}.",
                f"Must be set when the owner is {self.owner.value}.",
            )
        return self
