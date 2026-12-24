from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel
from hscaffold.model.extension.adapter.pm.linear.organization.exception import (
    SELinearOrganizationInvalidUrlKey,
)


class LinearOrganization(LinearModel):
    """The Linear organisation as ``Team`` selects it: ``{ urlKey }``.

    Attributes:
        url_key (str): The key of the organisation in its Linear URLs.
    """

    url_key: str = Field(description="The key of the organisation in its Linear URLs.")

    @field_validator("url_key", mode="before")
    def validate_url_key(cls, value: JsonValue) -> str:
        """Check that the url key is a non-empty string.

        Args:
            value (JsonValue): The raw url key.

        Returns:
            str: The stripped url key.

        Raises:
            SELinearOrganizationInvalidUrlKey: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearOrganizationInvalidUrlKey(
                f"Invalid url key: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
