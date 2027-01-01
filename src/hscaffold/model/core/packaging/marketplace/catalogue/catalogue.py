from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.catalogue.exception import (
    SEMarketplaceCatalogueInvalidName,
    SEMarketplaceCatalogueInvalidOwner,
    SEMarketplaceCatalogueInvalidPlugins,
)
from hscaffold.model.core.packaging.marketplace.catalogue.owner.exception import SEInvalidMarketplaceOwnerException
from hscaffold.model.core.packaging.marketplace.catalogue.owner.owner import MarketplaceOwner
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry


class MarketplaceCatalogue(BaseModel):
    """Catalogue of the plugins a marketplace offers.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): Name of the marketplace.
        owner (MarketplaceOwner): Owner of the marketplace, dumped under the key ``name``.
        plugins (List[CatalogueEntry]): The plugins listed.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the marketplace.")
    owner: MarketplaceOwner = Field(description="Owner of the marketplace.")
    plugins: List[CatalogueEntry] = Field(description="The plugins the marketplace lists.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case word.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEMarketplaceCatalogueInvalidName: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SEMarketplaceCatalogueInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case word, such as ticket-plan.",
        )

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: Union[JsonValue, MarketplaceOwner]) -> MarketplaceOwner:
        """Check that the owner holds one non-blank name and nothing else.

        Args:
            value (Union[JsonValue, MarketplaceOwner]): The raw owner.

        Returns:
            MarketplaceOwner: The owner, its name stripped.

        Raises:
            SEMarketplaceCatalogueInvalidOwner: If the value is neither an owner nor a mapping of ``name`` alone to a
                non-blank string.
        """
        try:
            return MarketplaceOwner.model_validate(value)
        except (SEInvalidMarketplaceOwnerException, ValidationError) as error:
            raise SEMarketplaceCatalogueInvalidOwner(
                f"Invalid owner: {value!r}.",
                "Must be a mapping of 'name' alone to a non-blank string.",
            ) from error

    @field_serializer("owner")
    def serialize_owner(self, owner: MarketplaceOwner) -> Dict[str, str]:
        """Write the owner back as the mapping of ``name``.

        Args:
            owner (MarketplaceOwner): The owner of the marketplace.

        Returns:
            Dict[str, str]: The owner's name under the key ``name``.
        """
        return {"name": owner.name}

    @field_validator("plugins", mode="before")
    def validate_plugins(cls, value: Union[JsonValue, List[CatalogueEntry]]) -> List[CatalogueEntry]:
        """Check that the plugins are a list of at least one entry.

        Args:
            value (Union[JsonValue, List[CatalogueEntry]]): The raw plugins.

        Returns:
            List[CatalogueEntry]: The entries.

        Raises:
            SEMarketplaceCatalogueInvalidPlugins: If the value is not a non-empty list of entries or mappings.
            SEInvalidCatalogueEntryException: If a mapping holds an invalid field.
        """
        if isinstance(value, list) and value and all(isinstance(item, (dict, CatalogueEntry)) for item in value):
            return [CatalogueEntry.model_validate(item) for item in value]
        raise SEMarketplaceCatalogueInvalidPlugins(
            f"Invalid plugins: {value!r}.",
            "Must be a list of at least one catalogue entry.",
        )
