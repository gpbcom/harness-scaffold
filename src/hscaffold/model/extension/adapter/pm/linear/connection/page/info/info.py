from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.exception import (
    SELinearPageInfoInvalidEndCursor,
    SELinearPageInfoInvalidHasNextPage,
)
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearPageInfo(LinearModel):
    """The ``pageInfo { hasNextPage endCursor }`` of one page of a Linear connection.

    Attributes:
        has_next_page (bool): Whether another page follows this one.
        end_cursor (Optional[str]): The cursor the next page starts after.
    """

    has_next_page: bool = Field(description="Whether another page follows this one.")
    end_cursor: Optional[str] = Field(default=None, description="The cursor the next page starts after.")

    @field_validator("has_next_page", mode="before")
    def validate_has_next_page(cls, value: JsonValue) -> bool:
        """Check that the next page flag is a boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SELinearPageInfoInvalidHasNextPage: If the value is not a boolean.
        """
        if not isinstance(value, bool):
            raise SELinearPageInfoInvalidHasNextPage(
                f"Invalid has next page: {value!r}.",
                "Must be a boolean.",
            )
        return value

    @field_validator("end_cursor", mode="before")
    def validate_end_cursor(cls, value: JsonValue) -> Optional[str]:
        """Check that the end cursor is absent or a non-empty string.

        Args:
            value (JsonValue): The raw end cursor.

        Returns:
            Optional[str]: The stripped end cursor, or ``None``.

        Raises:
            SELinearPageInfoInvalidEndCursor: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SELinearPageInfoInvalidEndCursor(
                f"Invalid end cursor: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
