from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.vendor.exception import (
    SEVendorCatalogInvalidModels,
    SEVendorCatalogInvalidProviders,
    SEVendorCatalogInvalidTools,
)


class VendorCatalog(BaseModel):
    """The provider, tool and model words a workflow pack may not hold.

    Attributes:
        providers (List[str]): The provider words, lower-cased.
        tools (List[str]): The tool words, lower-cased.
        models (List[str]): The model words, lower-cased.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    providers: List[str] = Field(default_factory=list, description="The provider words, lower-cased.")
    tools: List[str] = Field(default_factory=list, description="The tool words, lower-cased.")
    models: List[str] = Field(default_factory=list, description="The model words, lower-cased.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _lowered(self, value: JsonValue) -> Optional[List[str]]:
        """Strip and lower-case each item of a list of words.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[List[str]]: The words, or ``None`` when the value is no list of non-empty strings.
        """
        if not isinstance(value, list):
            return None
        words: List[str] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                return None
            words.append(item.strip().lower())
        return words

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("providers", mode="before")
    def validate_providers(cls, value: JsonValue) -> List[str]:
        """Keep ``None`` as an empty list and check that every provider is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The providers, stripped and lower-cased.

        Raises:
            SEVendorCatalogInvalidProviders: If the value is no list of non-empty strings.
        """
        words = [] if value is None else cls._lowered(cls, value)  # type: ignore[call-arg,arg-type]
        if words is None:
            raise SEVendorCatalogInvalidProviders(
                f"Invalid providers: {value!r}.", "Must be a list of non-empty strings."
            )
        return words

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> List[str]:
        """Keep ``None`` as an empty list and check that every tool is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The tools, stripped and lower-cased.

        Raises:
            SEVendorCatalogInvalidTools: If the value is no list of non-empty strings.
        """
        words = [] if value is None else cls._lowered(cls, value)  # type: ignore[call-arg,arg-type]
        if words is None:
            raise SEVendorCatalogInvalidTools(f"Invalid tools: {value!r}.", "Must be a list of non-empty strings.")
        return words

    @field_validator("models", mode="before")
    def validate_models(cls, value: JsonValue) -> List[str]:
        """Keep ``None`` as an empty list and check that every model is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The models, stripped and lower-cased.

        Raises:
            SEVendorCatalogInvalidModels: If the value is no list of non-empty strings.
        """
        words = [] if value is None else cls._lowered(cls, value)  # type: ignore[call-arg,arg-type]
        if words is None:
            raise SEVendorCatalogInvalidModels(f"Invalid models: {value!r}.", "Must be a list of non-empty strings.")
        return words

    def words(self) -> List[str]:
        """Return every word of the catalogue.

        Returns:
            List[str]: The providers, tools and models, once each, sorted.
        """
        return sorted(set(self.providers) | set(self.tools) | set(self.models))
