from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.project.exception import (
    SEGitLabProjectInvalidId,
    SEGitLabProjectInvalidNamespaceKind,
    SEGitLabProjectInvalidNamespacePath,
    SEGitLabProjectInvalidPathWithNamespace,
    SEGitLabProjectInvalidWebUrl,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabProject(PmModel):
    """The GitLab project the adapter works on.

    Attributes:
        ID_MIN (int): The smallest id GitLab gives.
        id (int): GitLab's id of the project.
        path_with_namespace (str): The path of the project with its namespace.
        web_url (str): The address of the project's web page.
        namespace_kind (Optional[str]): The kind of the project's namespace.
        namespace_path (Optional[str]): The full path of the project's namespace.
    """

    ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the project.")
    path_with_namespace: str = Field(description="The path of the project with its namespace.")
    web_url: str = Field(description="The address of the project's web page.")
    namespace_kind: Optional[str] = Field(default=None, description="The kind of the project's namespace.")
    namespace_path: Optional[str] = Field(default=None, description="The full path of the project's namespace.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabProjectInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabProjectInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of at least {cls.ID_MIN}.",
            )
        return value

    @field_validator("path_with_namespace", mode="before")
    def validate_path_with_namespace(cls, value: JsonValue) -> str:
        """Check that the path with namespace is a non-empty string.

        Args:
            value (JsonValue): The raw path with namespace.

        Returns:
            str: The stripped path with namespace.

        Raises:
            SEGitLabProjectInvalidPathWithNamespace: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabProjectInvalidPathWithNamespace(
                f"Invalid path with namespace: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("web_url", mode="before")
    def validate_web_url(cls, value: JsonValue) -> str:
        """Check that the web url is a non-empty string.

        Args:
            value (JsonValue): The raw web url.

        Returns:
            str: The stripped web url.

        Raises:
            SEGitLabProjectInvalidWebUrl: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabProjectInvalidWebUrl(
                f"Invalid web url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("namespace_kind", mode="before")
    def validate_namespace_kind(cls, value: JsonValue) -> Optional[str]:
        """Check that the namespace kind is absent or a non-empty string.

        Args:
            value (JsonValue): The raw namespace kind.

        Returns:
            Optional[str]: The stripped namespace kind, or ``None``.

        Raises:
            SEGitLabProjectInvalidNamespaceKind: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabProjectInvalidNamespaceKind(
                f"Invalid namespace kind: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("namespace_path", mode="before")
    def validate_namespace_path(cls, value: JsonValue) -> Optional[str]:
        """Check that the namespace path is absent or a non-empty string.

        Args:
            value (JsonValue): The raw namespace path.

        Returns:
            Optional[str]: The stripped namespace path, or ``None``.

        Raises:
            SEGitLabProjectInvalidNamespacePath: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabProjectInvalidNamespacePath(
                f"Invalid namespace path: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
