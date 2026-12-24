from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.milestone.exception import (
    SEMilestoneNodeInvalidId,
    SEMilestoneNodeInvalidNumber,
    SEMilestoneNodeInvalidTitle,
)


class MilestoneNode(GitHubGraphqlModel):
    """The milestone of an issue, as the issue documents select it.

    Attributes:
        id (str): The node id of the milestone.
        title (str): The title of the milestone.
        number (int): The number of the milestone in its repository.
    """

    id: str = Field(description="The node id of the milestone.")
    title: str = Field(description="The title of the milestone.")
    number: int = Field(description="The number of the milestone in its repository.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEMilestoneNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMilestoneNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEMilestoneNodeInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMilestoneNodeInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that the number is an integer of 1 or more.

        Args:
            value (JsonValue): The raw number.

        Returns:
            int: The number.

        Raises:
            SEMilestoneNodeInvalidNumber: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEMilestoneNodeInvalidNumber(
                f"Invalid number: {value!r}.",
                "Must be an integer of 1 or more.",
            )
        return value
