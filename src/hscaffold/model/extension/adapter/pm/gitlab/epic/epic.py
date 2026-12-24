from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.epic.exception import (
    SEGitLabEpicInvalidDescription,
    SEGitLabEpicInvalidId,
    SEGitLabEpicInvalidIid,
    SEGitLabEpicInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabEpic(PmModel):
    """A GitLab group epic.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        IID_MIN (ClassVar[int]): The smallest ``iid``.
        id (int): GitLab's id of the epic.
        iid (int): The id of the epic within its group.
        title (str): The title of the epic.
        description (Optional[str]): The description of the epic.
    """

    ID_MIN: ClassVar[int] = 1
    IID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the epic.")
    iid: int = Field(description="The id of the epic within its group.")
    title: str = Field(description="The title of the epic.")
    description: Optional[str] = Field(default=None, description="The description of the epic.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabEpicInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabEpicInvalidId(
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
            SEGitLabEpicInvalidIid: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.IID_MIN:
            raise SEGitLabEpicInvalidIid(
                f"Invalid iid: {value!r}.",
                f"Must be an integer of {cls.IID_MIN} or more.",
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
            SEGitLabEpicInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabEpicInvalidTitle(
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
            SEGitLabEpicInvalidDescription: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEGitLabEpicInvalidDescription(
                f"Invalid description: {value!r}.",
                "Must be a string.",
            )
        return value.strip() or None
