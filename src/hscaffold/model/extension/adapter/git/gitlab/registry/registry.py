from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.gitlab.registry.exception import (
    SEGitLabPackageRegistryInvalidKind,
    SEGitLabPackageRegistryInvalidPackage,
)


class GitLabPackageRegistry(BaseModel):
    """Where the files of a release go in the package registry of a GitLab project.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that the model loads.
        kind (str): The kind of GitLab package registry the release files go to.
        package (str): The package that holds the files.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    SECTION: ClassVar[str] = "gitlab-package-registry"

    kind: str = Field(description="The kind of GitLab package registry the release files go to.")
    package: str = Field(description="The package that holds the files.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> str:
        """Check that the kind is one segment of a path.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            str: The stripped kind.

        Raises:
            SEGitLabPackageRegistryInvalidKind: If the value is not a non-empty string without a slash.
        """
        if not isinstance(value, str) or not value.strip() or "/" in value:
            raise SEGitLabPackageRegistryInvalidKind(
                f"Invalid kind: {value!r}.",
                "Must be a non-empty string without a slash.",
            )
        return value.strip()

    @field_validator("package", mode="before")
    def validate_package(cls, value: JsonValue) -> str:
        """Check that the package is one segment of a path.

        Args:
            value (JsonValue): The raw package.

        Returns:
            str: The stripped package.

        Raises:
            SEGitLabPackageRegistryInvalidPackage: If the value is not a non-empty string without a slash.
        """
        if not isinstance(value, str) or not value.strip() or "/" in value:
            raise SEGitLabPackageRegistryInvalidPackage(
                f"Invalid package: {value!r}.",
                "Must be a non-empty string without a slash.",
            )
        return value.strip()
