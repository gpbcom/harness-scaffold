from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.catalogue.owner.exception import SEMarketplaceOwnerInvalidName


class MarketplaceOwner(BaseModel):
    """Owner of a marketplace.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        name (str): Name of the owner, never blank.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the owner.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-blank string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEMarketplaceOwnerInvalidName: If the value is not a non-blank string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEMarketplaceOwnerInvalidName(
            f"Invalid name: {value!r}.",  # noqa: E501
            "Must be a non-blank string.",
        )
