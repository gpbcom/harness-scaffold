from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.exception import SEScopeRootsInvalidHome, SEScopeRootsInvalidProject


class ScopeRoots(BaseModel):
    """The folders the two scopes are rooted at.

    Attributes:
        project (Path): The project folder, where ``harness.yaml`` is.
        home (Path): The user's folder, the root of the global scope.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    project: Path = Field(description="The project folder, where harness.yaml is.")
    home: Path = Field(description="The user's folder, the root of the global scope.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> Path:
        """Check that ``project`` is a path or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Path: The project folder.

        Raises:
            SEScopeRootsInvalidProject: If the value is neither a path nor a non-empty string.
        """
        if isinstance(value, Path):
            return value
        if isinstance(value, str) and value.strip():
            return Path(value.strip())
        raise SEScopeRootsInvalidProject(f"Invalid project: {value!r}.", "Must be a path or a non-empty string.")

    @field_validator("home", mode="before")
    def validate_home(cls, value: JsonValue) -> Path:
        """Check that ``home`` is a path or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Path: The home folder.

        Raises:
            SEScopeRootsInvalidHome: If the value is neither a path nor a non-empty string.
        """
        if isinstance(value, Path):
            return value
        if isinstance(value, str) and value.strip():
            return Path(value.strip())
        raise SEScopeRootsInvalidHome(f"Invalid home: {value!r}.", "Must be a path or a non-empty string.")

    def of(self, scope: AiToolScope) -> Path:
        """Give the root of one scope.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            Path: The project folder for the project scope, the home folder for the global scope.
        """
        match scope:
            case AiToolScope.PROJECT:
                return self.project
            case AiToolScope.GLOBAL:
                return self.home
