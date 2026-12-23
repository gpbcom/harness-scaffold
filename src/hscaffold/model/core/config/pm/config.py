from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.pm.column.config import ProjectManagementColumnsConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.core.config.pm.exception import (
    SEProjectManagementConfigInvalidProject,
    SEProjectManagementConfigInvalidSite,
    SEProjectManagementConfigInvalidTool,
)


class ProjectManagementConfig(HarnessSection):
    """The ``project-management`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``project-management``.
        SITE_SCHEMES (ClassVar[Tuple[str, ...]]): The schemes a site may use.
        tool (ProjectManagementTool): The project management tool.
        site (Optional[str]): The address of its site, if it has one.
        project (Optional[str]): The name of the project in the tool.
        columns (Optional[ProjectManagementColumnsConfig]): The column of each ticket state, absent unless written.
    """

    SECTION: ClassVar[str] = "project-management"
    SITE_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    tool: ProjectManagementTool = Field(description="The project management tool.")
    site: Optional[str] = Field(default=None, description="The http or https address of the tool's site.")
    project: Optional[str] = Field(default=None, description="The name of the project in the tool.")
    columns: Optional[ProjectManagementColumnsConfig] = Field(
        default=None, description="The column of each ticket state, absent unless written."
    )

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> JsonValue:
        """Check that the tool is one of the listed tools.

        Args:
            value (JsonValue): The raw tool, or a ``ProjectManagementTool``.

        Returns:
            JsonValue: The tool as a ``ProjectManagementTool``.

        Raises:
            SEProjectManagementConfigInvalidTool: If the value is not a listed tool.
        """
        if isinstance(value, ProjectManagementTool):
            return value
        if isinstance(value, str):
            try:
                return ProjectManagementTool(value.strip())
            except ValueError:
                pass
        raise SEProjectManagementConfigInvalidTool(
            f"Invalid project-management.tool: {value!r}.",
            f"Use one of: {', '.join(tool.value for tool in ProjectManagementTool)}.",
        )

    @field_validator("site", mode="before")
    def validate_site(cls, value: JsonValue) -> JsonValue:
        """Check that the site is an http or https address, without ever quoting it.

        Args:
            value (JsonValue): The raw site, or ``None``.

        Returns:
            JsonValue: The stripped site, or ``None``.

        Raises:
            SEProjectManagementConfigInvalidSite: If the value is not an http or https address.

        Notes:
            - **The value is never quoted**, because a refused site may be a pasted token (BR-F1-06).
        """
        if value is None:
            return None
        if isinstance(value, str):
            site = value.strip()
            if site and not any(character.isspace() for character in site):
                parts = urlsplit(site)
                if parts.scheme in cls.SITE_SCHEMES and parts.netloc:
                    return site
        raise SEProjectManagementConfigInvalidSite(
            "Invalid project-management.site: the value is not an http or https address.",
            "Give an address such as https://example.atlassian.net.",
        )

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> JsonValue:
        """Check that the project is a non-empty name on one line.

        Args:
            value (JsonValue): The raw project, or ``None``.

        Returns:
            JsonValue: The stripped project, or ``None``.

        Raises:
            SEProjectManagementConfigInvalidProject: If the value is not a name on one line.
        """
        if value is None:
            return None
        if isinstance(value, str):
            project = value.strip()
            if project and len(project.splitlines()) == 1:
                return project
        raise SEProjectManagementConfigInvalidProject(
            f"Invalid project-management.project: {value!r}.",
            "Give the name of the project on one line.",
        )
