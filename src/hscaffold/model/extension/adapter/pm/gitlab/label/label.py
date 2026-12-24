from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.label.exception import (
    SEGitLabLabelInvalidId,
    SEGitLabLabelInvalidName,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabLabel(PmModel):
    """A GitLab project label, with its integer id.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        id (int): GitLab's id of the label.
        name (str): The name of the label.
    """

    ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the label.")
    name: str = Field(description="The name of the label.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabLabelInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabLabelInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of {cls.ID_MIN} or more.",
            )
        return value

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEGitLabLabelInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabLabelInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
