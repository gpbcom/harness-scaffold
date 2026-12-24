from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.epic.epic import GitLabEpic
from hscaffold.model.extension.adapter.pm.gitlab.issue.exception import (
    SEGitLabIssueInvalidAssignees,
    SEGitLabIssueInvalidDescription,
    SEGitLabIssueInvalidEpic,
    SEGitLabIssueInvalidId,
    SEGitLabIssueInvalidIid,
    SEGitLabIssueInvalidLabels,
    SEGitLabIssueInvalidMilestone,
    SEGitLabIssueInvalidProjectId,
    SEGitLabIssueInvalidState,
    SEGitLabIssueInvalidTitle,
    SEGitLabIssueInvalidWebUrl,
)
from hscaffold.model.extension.adapter.pm.gitlab.milestone.milestone import GitLabMilestone
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabIssue(PmModel):
    """A GitLab project issue.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        IID_MIN (ClassVar[int]): The smallest ``iid``.
        PROJECT_ID_MIN (ClassVar[int]): The smallest ``project_id``.
        id (int): GitLab's global id of the issue.
        iid (int): The number of the issue in its project.
        project_id (int): GitLab's id of the issue's project.
        title (str): The title of the issue.
        state (str): The state of the issue.
        web_url (str): The address of the issue's web page.
        description (Optional[str]): The description of the issue.
        labels (List[str]): The names of its labels.
        milestone (Optional[GitLabMilestone]): The milestone of the issue.
        epic (Optional[GitLabEpic]): The epic of the issue.
        assignees (List[GitLabUser]): The users the issue is assigned to.
    """

    ID_MIN: ClassVar[int] = 1
    IID_MIN: ClassVar[int] = 1
    PROJECT_ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's global id of the issue.")
    iid: int = Field(description="The number of the issue in its project.")
    project_id: int = Field(description="GitLab's id of the issue's project.")
    title: str = Field(description="The title of the issue.")
    state: str = Field(description="The state of the issue.")
    web_url: str = Field(description="The address of the issue's web page.")
    description: Optional[str] = Field(default=None, description="The description of the issue.")
    labels: List[str] = Field(default_factory=list, description="The names of its labels.")
    milestone: Optional[GitLabMilestone] = Field(default=None, description="The milestone of the issue.")
    epic: Optional[GitLabEpic] = Field(default=None, description="The epic of the issue.")
    assignees: List[GitLabUser] = Field(default_factory=list, description="The users the issue is assigned to.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabIssueInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabIssueInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of {cls.ID_MIN} or more.",
            )
        return value

    @field_validator("iid", mode="before")
    def validate_iid(cls, value: JsonValue) -> int:
        """Check that the iid is an integer of 1 or more.

        Args:
            value (JsonValue): The raw iid.

        Returns:
            int: The iid.

        Raises:
            SEGitLabIssueInvalidIid: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.IID_MIN:
            raise SEGitLabIssueInvalidIid(
                f"Invalid iid: {value!r}.",
                f"Must be an integer of {cls.IID_MIN} or more.",
            )
        return value

    @field_validator("project_id", mode="before")
    def validate_project_id(cls, value: JsonValue) -> int:
        """Check that the project id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw project id.

        Returns:
            int: The project id.

        Raises:
            SEGitLabIssueInvalidProjectId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.PROJECT_ID_MIN:
            raise SEGitLabIssueInvalidProjectId(
                f"Invalid project id: {value!r}.",
                f"Must be an integer of {cls.PROJECT_ID_MIN} or more.",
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
            SEGitLabIssueInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabIssueInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> Optional[str]:
        """Check that the description is absent or a string, a blank one read as absent.

        Args:
            value (JsonValue): The raw description.

        Returns:
            Optional[str]: The stripped description, or ``None`` when it is absent or blank.

        Raises:
            SEGitLabIssueInvalidDescription: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEGitLabIssueInvalidDescription(
                f"Invalid description: {value!r}.",
                "Must be a string.",
            )
        return value.strip() or None

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that the state is a non-empty string.

        Args:
            value (JsonValue): The raw state.

        Returns:
            str: The stripped state.

        Raises:
            SEGitLabIssueInvalidState: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabIssueInvalidState(
                f"Invalid state: {value!r}.",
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
            SEGitLabIssueInvalidWebUrl: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabIssueInvalidWebUrl(
                f"Invalid web url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> List[str]:
        """Check that the labels are a list of non-empty strings, ``None`` read as an empty one.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            List[str]: The stripped labels.

        Raises:
            SEGitLabIssueInvalidLabels: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        items = [item.strip() for item in value if isinstance(item, str)] if isinstance(value, list) else []
        if not isinstance(value, list) or len(items) != len(value) or not all(items):
            raise SEGitLabIssueInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return items

    @field_validator("milestone", mode="before")
    def validate_milestone(cls, value: Union[JsonValue, GitLabMilestone]) -> Union[JsonValue, GitLabMilestone]:
        """Check that the milestone is absent, a mapping or a ``GitLabMilestone``.

        Args:
            value (Union[JsonValue, GitLabMilestone]): The raw milestone.

        Returns:
            Union[JsonValue, GitLabMilestone]: The value unchanged, for pydantic to validate.

        Raises:
            SEGitLabIssueInvalidMilestone: If the value is neither ``None``, a mapping nor a ``GitLabMilestone``.
        """
        if value is not None and not isinstance(value, (dict, GitLabMilestone)):
            raise SEGitLabIssueInvalidMilestone(
                f"Invalid milestone: {value!r}.",
                "Must be a GitLabMilestone or absent.",
            )
        return value

    @field_validator("epic", mode="before")
    def validate_epic(cls, value: Union[JsonValue, GitLabEpic]) -> Union[JsonValue, GitLabEpic]:
        """Check that the epic is absent, a mapping or a ``GitLabEpic``.

        Args:
            value (Union[JsonValue, GitLabEpic]): The raw epic.

        Returns:
            Union[JsonValue, GitLabEpic]: The value unchanged, for pydantic to validate.

        Raises:
            SEGitLabIssueInvalidEpic: If the value is neither ``None``, a mapping nor a ``GitLabEpic``.
        """
        if value is not None and not isinstance(value, (dict, GitLabEpic)):
            raise SEGitLabIssueInvalidEpic(
                f"Invalid epic: {value!r}.",
                "Must be a GitLabEpic or absent.",
            )
        return value

    @field_validator("assignees", mode="before")
    def validate_assignees(cls, value: JsonValue) -> JsonValue:
        """Check that the assignees are a list, ``None`` read as an empty one.

        Args:
            value (JsonValue): The raw assignees.

        Returns:
            JsonValue: The list unchanged, for pydantic to validate.

        Raises:
            SEGitLabIssueInvalidAssignees: If the value is neither ``None`` nor a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGitLabIssueInvalidAssignees(
                f"Invalid assignees: {value!r}.",
                "Must be a list.",
            )
        return value
