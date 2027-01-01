from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.brief.untrusted.exception import (
    SEUntrustedTemplateInvalidFields,
    SEUntrustedTemplateInvalidPath,
)


class UntrustedTemplate(BaseModel):
    """One brief template that takes outside text, an entry of the section ``untrusted-briefs`` of ``app.yaml``.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The shape of a placeholder name, in kebab-case.
        path (str): The path of the template below ``conf/templates``.
        fields (List[str]): The untrusted placeholders of the template.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    path: str = Field(description="The path of the template below conf/templates.")
    fields: List[str] = Field(description="The untrusted placeholders of the template.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Strip the path and check that it stays below ``conf/templates``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEUntrustedTemplateInvalidPath: If the value is no relative POSIX path of a ``.md`` file.
        """
        path = value.strip() if isinstance(value, str) else ""
        if not path.endswith(".md") or "\\" in path or any(segment in ("", ".", "..") for segment in path.split("/")):
            raise SEUntrustedTemplateInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path of a .md file below conf/templates."
            )
        return path

    @field_validator("fields", mode="before")
    def validate_fields(cls, value: JsonValue) -> List[str]:
        """Strip the placeholder names and check them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped names.

        Raises:
            SEUntrustedTemplateInvalidFields: If the value is no non-empty list of distinct names that match
                ``NAME_PATTERN``.
        """
        items = value if isinstance(value, list) else []
        names = [item.strip() for item in items if isinstance(item, str)]
        if (
            not items
            or len(names) != len(items)
            or len(set(names)) != len(names)
            or not all(fullmatch(cls.NAME_PATTERN, name) for name in names)
        ):
            raise SEUntrustedTemplateInvalidFields(
                f"Invalid fields: {value!r}.", "Must be a non-empty list of distinct kebab-case names."
            )
        return names
