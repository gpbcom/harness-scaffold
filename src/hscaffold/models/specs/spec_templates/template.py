from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.specs.spec_templates.enums import SpecTemplateKind
from hscaffold.models.specs.spec_templates.exceptions import (
    SESpecTemplateInvalidFile,
    SESpecTemplateInvalidId,
    SESpecTemplateInvalidKind,
    SESpecTemplateInvalidRequiredSections,
    SESpecTemplateInvalidTarget,
    SESpecTemplateInvalidVersion,
)


class SpecTemplate(BaseModel):
    """The metadata of one shipped specification template, one entry of a ``templates.yaml``.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of a template id, in kebab-case.
        SECTION_PREFIX (ClassVar[str]): The prefix of a required section heading.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        id (str): The id of the template.
        version (str): The version of the template.
        kind (SpecTemplateKind): The kind of page the template makes.
        file (str): The path of the template file, relative to the folder of ``templates.yaml``.
        target (str): The path the template is written to, relative to the specifications folder.
        required_sections (List[str]): The headings the written page must hold.
    """

    ID_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    SECTION_PREFIX: ClassVar[str] = "## "
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    id: str = Field(description="The id of the template.")
    version: str = Field(description="The version of the template.")
    kind: SpecTemplateKind = Field(description="The kind of page the template makes.")
    file: str = Field(description="The path of the template file, relative to the folder of templates.yaml.")
    target: str = Field(description="The path the template is written to, relative to the specifications folder.")
    required_sections: List[str] = Field(
        default_factory=list,
        alias="required-sections",
        description="The headings the written page must hold.",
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

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a kebab-case string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SESpecTemplateInvalidId: If the value is no string or does not match ``ID_PATTERN``.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None or not re.match(cls.ID_PATTERN, text):
            raise SESpecTemplateInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a lower-case kebab-case string.",
            )
        return text

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SESpecTemplateInvalidVersion: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecTemplateInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> SpecTemplateKind:
        """Check that ``kind`` is a specification template kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecTemplateKind: The kind.

        Raises:
            SESpecTemplateInvalidKind: If the value is no kind.
        """
        if isinstance(value, SpecTemplateKind):
            return value
        allowed = [kind.value for kind in SpecTemplateKind]
        text = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecTemplateKind(text)
        raise SESpecTemplateInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecTemplateInvalidFile: If the value is not a relative path.
        """
        text = cls._relative(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecTemplateInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative path with forward slashes that stays inside its folder.",
            )
        return text

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that ``target`` is a relative path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecTemplateInvalidTarget: If the value is not a relative path.
        """
        text = cls._relative(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESpecTemplateInvalidTarget(
                f"Invalid target: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the specifications folder.",
            )
        return text

    @field_validator("required_sections", mode="before")
    def validate_required_sections(cls, value: JsonValue) -> List[str]:
        """Check that every required section is a level-two heading and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped headings, empty when the value is ``None``.

        Raises:
            SESpecTemplateInvalidRequiredSections: If the value is no list or an item is no heading.
        """
        if value is None:
            return []
        items = [cls._stripped(cls, item) for item in value] if isinstance(value, list) else None  # type: ignore[call-arg,arg-type]
        if items is None or any(item is None or not item.startswith(cls.SECTION_PREFIX) for item in items):
            raise SESpecTemplateInvalidRequiredSections(
                f"Invalid required-sections: {value!r}.",
                "Must be a list of headings that start with '## '.",
            )
        return [item for item in items if item is not None]
