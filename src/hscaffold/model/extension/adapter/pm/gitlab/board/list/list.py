from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.board.list.exception import (
    SEGitLabBoardListInvalidId,
    SEGitLabBoardListInvalidLabel,
    SEGitLabBoardListInvalidPosition,
)
from hscaffold.model.extension.adapter.pm.gitlab.label.label import GitLabLabel
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabBoardList(PmModel):
    """One list of a GitLab issue board.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        POSITION_MIN (ClassVar[int]): The smallest ``position``.
        id (int): GitLab's id of the list.
        position (int): The place of the list on its board.
        label (Optional[GitLabLabel]): The label of the list, none for an assignee or milestone list.
    """

    ID_MIN: ClassVar[int] = 1
    POSITION_MIN: ClassVar[int] = 0

    id: int = Field(description="GitLab's id of the list.")
    position: int = Field(default=0, description="The place of the list on its board.")
    label: Optional[GitLabLabel] = Field(default=None, description="The label of the list.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabBoardListInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabBoardListInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of {cls.ID_MIN} or more.",
            )
        return value

    @field_validator("position", mode="before")
    def validate_position(cls, value: JsonValue) -> int:
        """Check that the position is an integer of 0 or more, ``None`` read as 0.

        Args:
            value (JsonValue): The raw position.

        Returns:
            int: The position.

        Raises:
            SEGitLabBoardListInvalidPosition: If the value is neither ``None`` nor an integer of 0 or more.
        """
        if value is None:
            return cls.POSITION_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.POSITION_MIN:
            raise SEGitLabBoardListInvalidPosition(
                f"Invalid position: {value!r}.",
                f"Must be an integer of {cls.POSITION_MIN} or more.",
            )
        return value

    @field_validator("label", mode="before")
    def validate_label(cls, value: Union[JsonValue, GitLabLabel]) -> Union[JsonValue, GitLabLabel]:
        """Check that the label is absent, a mapping or a ``GitLabLabel``.

        Args:
            value (Union[JsonValue, GitLabLabel]): The raw label.

        Returns:
            Union[JsonValue, GitLabLabel]: The value unchanged, for pydantic to validate.

        Raises:
            SEGitLabBoardListInvalidLabel: If the value is neither ``None``, a mapping nor a ``GitLabLabel``.
        """
        if value is not None and not isinstance(value, (dict, GitLabLabel)):
            raise SEGitLabBoardListInvalidLabel(
                f"Invalid label: {value!r}.",
                "Must be a GitLabLabel or absent.",
            )
        return value
