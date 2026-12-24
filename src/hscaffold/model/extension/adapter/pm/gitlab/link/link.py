from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.link.exception import (
    SEGitLabIssueLinkInvalidIid,
    SEGitLabIssueLinkInvalidLinkType,
    SEGitLabIssueLinkInvalidProjectId,
    SEGitLabIssueLinkInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabIssueLink(PmModel):
    """One link of a GitLab issue.

    Attributes:
        iid (int): The number of the linked issue in its project.
        project_id (int): GitLab's id of the linked issue's project.
        title (str): The title of the linked issue.
        link_type (str): The kind of the link.
    """

    iid: int = Field(description="The number of the linked issue in its project.")
    project_id: int = Field(description="GitLab's id of the linked issue's project.")
    title: str = Field(description="The title of the linked issue.")
    link_type: str = Field(description="The kind of the link.")

    @field_validator("iid", mode="before")
    def validate_iid(cls, value: JsonValue) -> int:
        """Check that the iid is an integer.

        Args:
            value (JsonValue): The raw iid.

        Returns:
            int: The iid.

        Raises:
            SEGitLabIssueLinkInvalidIid: If the value is not an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int):
            raise SEGitLabIssueLinkInvalidIid(
                f"Invalid iid: {value!r}.",
                "Must be an integer.",
            )
        return value

    @field_validator("project_id", mode="before")
    def validate_project_id(cls, value: JsonValue) -> int:
        """Check that the project id is an integer.

        Args:
            value (JsonValue): The raw project id.

        Returns:
            int: The project id.

        Raises:
            SEGitLabIssueLinkInvalidProjectId: If the value is not an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int):
            raise SEGitLabIssueLinkInvalidProjectId(
                f"Invalid project id: {value!r}.",
                "Must be an integer.",
            )
        return value

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEGitLabIssueLinkInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabIssueLinkInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("link_type", mode="before")
    def validate_link_type(cls, value: JsonValue) -> str:
        """Check that the link type is a non-empty string.

        Args:
            value (JsonValue): The raw link type.

        Returns:
            str: The stripped link type.

        Raises:
            SEGitLabIssueLinkInvalidLinkType: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabIssueLinkInvalidLinkType(
                f"Invalid link type: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
