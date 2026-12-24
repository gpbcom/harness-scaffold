from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.milestone.exception import (
    SEGitLabMilestoneInvalidId,
    SEGitLabMilestoneInvalidState,
    SEGitLabMilestoneInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabMilestone(PmModel):
    """A GitLab project milestone.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        id (int): GitLab's id of the milestone.
        title (str): The title of the milestone.
        state (Optional[str]): GitLab's state of the milestone.
    """

    ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the milestone.")
    title: str = Field(description="The title of the milestone.")
    state: Optional[str] = Field(default=None, description="GitLab's state of the milestone.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabMilestoneInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabMilestoneInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of {cls.ID_MIN} or more.",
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
            SEGitLabMilestoneInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabMilestoneInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> Optional[str]:
        """Check that the state is absent or a non-empty string.

        Args:
            value (JsonValue): The raw state.

        Returns:
            Optional[str]: The stripped state, or ``None``.

        Raises:
            SEGitLabMilestoneInvalidState: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabMilestoneInvalidState(
                f"Invalid state: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
