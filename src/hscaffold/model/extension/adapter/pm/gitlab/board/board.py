from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.board.exception import (
    SEGitLabBoardInvalidId,
    SEGitLabBoardInvalidLists,
    SEGitLabBoardInvalidName,
)
from hscaffold.model.extension.adapter.pm.gitlab.board.list.list import GitLabBoardList
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabBoard(PmModel):
    """A GitLab issue board.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        id (int): GitLab's id of the board.
        name (str): The name of the board.
        lists (List[GitLabBoardList]): The lists of the board.
    """

    ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the board.")
    name: str = Field(description="The name of the board.")
    lists: List[GitLabBoardList] = Field(default_factory=list, description="The lists of the board.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabBoardInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabBoardInvalidId(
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
            SEGitLabBoardInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabBoardInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("lists", mode="before")
    def validate_lists(cls, value: JsonValue) -> JsonValue:
        """Check that the lists are a list, ``None`` read as an empty one.

        Args:
            value (JsonValue): The raw lists.

        Returns:
            JsonValue: The list unchanged, for pydantic to validate.

        Raises:
            SEGitLabBoardInvalidLists: If the value is neither ``None`` nor a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGitLabBoardInvalidLists(
                f"Invalid lists: {value!r}.",
                "Must be a list.",
            )
        return value
