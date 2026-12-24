from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.freeze.listing.exception import (
    SEKindListingInvalidKind,
    SEKindListingInvalidNames,
)
from hscaffold.model.extension.registry.enums import RegistryKind


class KindListing(BaseModel):
    """The names that the registry finds for one kind.

    Attributes:
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        kind (RegistryKind): The registry kind.
        names (List[str]): The names of the kind, in the order given.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    kind: RegistryKind = Field(description="The kind of the registry.")
    names: List[str] = Field(description="The names that the registry finds for the kind.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> RegistryKind:
        """Check that the kind is a registry kind.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            RegistryKind: The kind.

        Raises:
            SEKindListingInvalidKind: If the value is not the value of a registry kind.
        """
        if isinstance(value, str) and value.strip() in {kind.value for kind in RegistryKind}:
            return RegistryKind(value.strip())
        raise SEKindListingInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be a registry kind, such as language-pack.",
        )

    @field_validator("names", mode="before")
    def validate_names(cls, value: JsonValue) -> List[str]:
        """Check that the names are a list of texts that are not empty.

        Args:
            value (JsonValue): The raw names.

        Returns:
            List[str]: The names, stripped, in the order given.

        Raises:
            SEKindListingInvalidNames: If the value is not a list of non-empty texts.
        """
        if isinstance(value, list):
            names = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if len(names) == len(value):
                return names
        raise SEKindListingInvalidNames(
            f"Invalid names: {value!r}.",
            "Must be a list of non-empty texts.",
        )
