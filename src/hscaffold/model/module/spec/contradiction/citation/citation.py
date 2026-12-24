from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.contradiction.citation.exception import (
    SELineCitationInvalidLine,
    SELineCitationInvalidSpecIds,
)


class LineCitation(BaseModel):
    """The specification IDs cited on one line of a page.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        line (int): The line, from 1.
        spec_ids (List[str]): The IDs cited, sorted and unique.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    line: int = Field(description="The line of the page, from 1.")
    spec_ids: List[str] = Field(description="The IDs cited on the line, sorted and unique.")

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, never a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SELineCitationInvalidLine: If the value is no integer of at least ``LINE_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SELineCitationInvalidLine(
                f"Invalid line: {value!r}.",  # noqa: E501
                f"Must be an integer of at least {cls.LINE_MIN}.",
            )
        return value

    @field_validator("spec_ids", mode="before")
    def validate_spec_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_ids`` is a non-empty, sorted list of distinct IDs, and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped IDs.

        Raises:
            SELineCitationInvalidSpecIds: If the value is no such list.
        """
        if isinstance(value, list) and value and all(isinstance(item, str) and item.strip() for item in value):
            spec_ids = [str(item).strip() for item in value]
            if spec_ids == sorted(set(spec_ids)):
                return spec_ids
        raise SELineCitationInvalidSpecIds(
            f"Invalid spec_ids: {value!r}.",  # noqa: E501
            "Must be a non-empty sorted list of distinct IDs.",
        )
