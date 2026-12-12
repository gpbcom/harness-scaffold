from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.config.harness_section import HarnessSection
from hscaffold.models.config.project.exceptions import (
    SEProjectConfigInvalidDescription,
    SEProjectConfigInvalidName,
)


class ProjectConfig(HarnessSection):
    """The ``project`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        NAME_MIN (ClassVar[int]): The fewest characters of ``name``.
        NAME_MAX (ClassVar[int]): The most characters of ``name``.
        DESCRIPTION_MAX (ClassVar[int]): The most characters of ``description``.
        name (str): The name of the project.
        description (Optional[str]): A one-line description of the project.
    """

    SECTION: ClassVar[str] = "project"
    NAME_MIN: ClassVar[int] = 1
    NAME_MAX: ClassVar[int] = 100
    DESCRIPTION_MAX: ClassVar[int] = 200

    name: str = Field(description="The name of the project.")
    description: Optional[str] = Field(default=None, description="A one-line description of the project.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check and strip the name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEProjectConfigInvalidName: If it is not a str of 1 to 100 characters once stripped.
        """
        if isinstance(value, str):
            stripped = value.strip()
            if ProjectConfig.NAME_MIN <= len(stripped) <= ProjectConfig.NAME_MAX:
                return stripped
        raise SEProjectConfigInvalidName(
            f"Invalid project.name: {value!r}.",
            f"Give a string of {ProjectConfig.NAME_MIN} to {ProjectConfig.NAME_MAX} characters.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> Optional[str]:
        """Check and strip the description.

        Args:
            value (JsonValue): The raw description.

        Returns:
            Optional[str]: The stripped description, or ``None``.

        Raises:
            SEProjectConfigInvalidDescription: If it is not a one-line str of 1 to 200 characters once stripped.
        """
        if value is None:
            return None
        if isinstance(value, str):
            stripped = value.strip()
            if stripped and len(stripped) <= ProjectConfig.DESCRIPTION_MAX and not any(c in stripped for c in "\r\n"):
                return stripped
        raise SEProjectConfigInvalidDescription(
            f"Invalid project.description: {value!r}.",
            f"Give one line of 1 to {ProjectConfig.DESCRIPTION_MAX} characters.",
        )
