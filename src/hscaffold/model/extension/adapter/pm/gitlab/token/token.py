from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.token.exception import (
    SEGitLabAccessTokenInvalidScopes,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabAccessToken(PmModel):
    """The record of a GitLab access token, read for its scopes only.

    Attributes:
        scopes (List[str]): The scopes of the token.
    """

    scopes: List[str] = Field(description="The scopes of the token.")

    @field_validator("scopes", mode="before")
    def validate_scopes(cls, value: JsonValue) -> List[str]:
        """Check that the scopes are a list of non-empty strings.

        Args:
            value (JsonValue): The raw scopes.

        Returns:
            List[str]: The stripped scopes.

        Raises:
            SEGitLabAccessTokenInvalidScopes: If the value is not a list of non-empty strings.
        """
        items = [item.strip() for item in value if isinstance(item, str)] if isinstance(value, list) else []
        if not isinstance(value, list) or len(items) != len(value) or not all(items):
            raise SEGitLabAccessTokenInvalidScopes(
                f"Invalid scopes: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return items
