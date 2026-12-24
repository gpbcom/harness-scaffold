from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.page.info.exception import (
    SEPageInfoInvalidEndCursor,
    SEPageInfoInvalidHasNextPage,
)


class PageInfo(GitHubGraphqlModel):
    """The ``pageInfo`` of a paged connection.

    Attributes:
        has_next_page (bool): Whether a next page exists.
        end_cursor (Optional[str]): The cursor that reads the next page, if any.
    """

    has_next_page: bool = Field(description="Whether a next page exists.")
    end_cursor: Optional[str] = Field(default=None, description="The cursor that reads the next page, if any.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("has_next_page", mode="before")
    def validate_has_next_page(cls, value: JsonValue) -> bool:
        """Check that the flag of a next page is a boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SEPageInfoInvalidHasNextPage: If the value is not a boolean.
        """
        if not isinstance(value, bool):
            raise SEPageInfoInvalidHasNextPage(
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
            Optional[str]: The stripped cursor, or ``None``.

        Raises:
            SEPageInfoInvalidEndCursor: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPageInfoInvalidEndCursor(
                f"Invalid end cursor: {value!r}.",
                "Must be a non-empty string or null.",
            )
        return value.strip()
