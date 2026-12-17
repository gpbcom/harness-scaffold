from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.exception import (
    SEFileSpecInvalidKind,
    SEFileSpecInvalidPath,
    SEFileSpecInvalidRepositoryOnly,
    SEFileSpecInvalidTemplate,
    SEFileSpecInvalidTemplateVersion,
)


class FileSpec(BaseModel):
    """One file an adapter writes for its AI tool.

    Attributes:
        kind (FileKind): The kind of file.
        path (str): The path, relative to the root of the scope, with ``/`` separators.
        template (str): The id of the template the file is written from.
        template_version (str): The version of that template.
        repository_only (bool): Whether the file belongs to one repository and never goes to the global scope.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: FileKind = Field(description="The kind of file.")
    path: str = Field(description="The path, relative to the root of the scope, with / separators.")
    template: str = Field(description="The id of the template the file is written from.")
    template_version: str = Field(description="The version of that template.")
    repository_only: bool = Field(
        default=False,
        description="Whether the file belongs to one repository and never goes to the global scope.",
    )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FileKind:
        """Check that the kind is a ``FileKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            FileKind: The kind.

        Raises:
            SEFileSpecInvalidKind: If the value is not a kind.
        """
        if isinstance(value, FileKind):
            return value
        if isinstance(value, str) and value in {kind.value for kind in FileKind}:
            return FileKind(value)
        raise SEFileSpecInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in FileKind)}.",
        )

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that the path is relative, with ``/`` separators, and stays under the root.

        Args:
            value (JsonValue): The raw path.

        Returns:
            str: The stripped path.

        Raises:
            SEFileSpecInvalidPath: If the value is not such a path.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFileSpecInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a non-empty string.",
            )
        path = value.strip()
        if "\\" in path or path.startswith(("/", "~")) or path[1:2] == ":" or ".." in path.split("/"):
            raise SEFileSpecInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be relative to the root, with / separators, no drive and no .. segment.",
            )
        return path

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that the template id is a non-empty string.

        Args:
            value (JsonValue): The raw template id.

        Returns:
            str: The stripped template id.

        Raises:
            SEFileSpecInvalidTemplate: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFileSpecInvalidTemplate(
                f"Invalid template: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("template_version", mode="before")
    def validate_template_version(cls, value: JsonValue) -> str:
        """Check that the template version is a non-empty string.

        Args:
            value (JsonValue): The raw template version.

        Returns:
            str: The stripped template version.

        Raises:
            SEFileSpecInvalidTemplateVersion: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFileSpecInvalidTemplateVersion(
                f"Invalid template_version: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("repository_only", mode="before")
    def validate_repository_only(cls, value: Optional[JsonValue]) -> bool:
        """Check that the flag is a bool.

        Args:
            value (Optional[JsonValue]): The raw flag.

        Returns:
            bool: The flag, ``False`` when it is ``None``.

        Raises:
            SEFileSpecInvalidRepositoryOnly: If the value is not a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEFileSpecInvalidRepositoryOnly(
                f"Invalid repository_only: {value!r}.",
                "Must be a bool.",
            )
        return value
