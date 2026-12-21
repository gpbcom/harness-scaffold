from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.document.catalog.exception import (
    SEDocumentIconCatalogDuplicateIcon,
    SEDocumentIconCatalogDuplicateName,
    SEDocumentIconCatalogInvalidIcons,
)
from hscaffold.model.module.document.icon.icon import DocumentIcon


class DocumentIconCatalog(BaseModel):
    """The whole document icon list, an icon and a name each used once.

    Attributes:
        icons (List[DocumentIcon]): The entries of the list.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    icons: List[DocumentIcon] = Field(description="The entries of the list.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("icons", mode="before")
    def validate_icons(cls, value: JsonValue) -> JsonValue:
        """Check that ``icons`` is a non-empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEDocumentIconCatalogInvalidIcons: If the value is no list or is empty.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEDocumentIconCatalogInvalidIcons(f"Invalid icons: {value!r}.", "Must be a non-empty list.")
        return value

    @model_validator(mode="after")
    def validate_unique(self) -> DocumentIconCatalog:  # noqa: N804
        """Check that no name and no icon is used twice.

        Returns:
            DocumentIconCatalog: The catalog.

        Raises:
            SEDocumentIconCatalogDuplicateName: If two entries share a name.
            SEDocumentIconCatalogDuplicateIcon: If two entries share an icon.
        """
        names: Dict[str, str] = {}
        symbols: Dict[str, str] = {}
        for entry in self.icons:
            if entry.name in names:
                raise SEDocumentIconCatalogDuplicateName(
                    f"Duplicate name: {entry.name!r}.", "Each name must be used once."
                )
            names[entry.name] = entry.name
            if entry.icon in symbols:
                raise SEDocumentIconCatalogDuplicateIcon(
                    f"Duplicate icon: {entry.icon!r}, used by {symbols[entry.icon]!r} and {entry.name!r}.",
                    "Each icon must be used once.",
                )
            symbols[entry.icon] = entry.name
        return self
