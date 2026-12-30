from __future__ import annotations

# Standard library imports
import re
from typing import Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.index.entry.entry import PackIndexEntry
from hscaffold.model.extension.registry.source.index.entry.exception import SEInvalidPackIndexEntryException
from hscaffold.model.extension.registry.source.index.match.exception import (
    SEPackIndexMatchInvalidEntry,
    SEPackIndexMatchInvalidIndex,
)


class PackIndexMatch(BaseModel):
    """An entry of a pack index with the index it was found in.

    Attributes:
        entry (PackIndexEntry): The entry found.
        index (str): The index and its tag, as ``<url>@<tag>``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    entry: PackIndexEntry = Field(description="The entry found.")
    index: str = Field(description="The index the entry was found in and its tag, as <url>@<tag>.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("entry", mode="before")
    def validate_entry(cls, value: Union[JsonValue, PackIndexEntry]) -> PackIndexEntry:
        """Check that ``entry`` is an entry or a mapping that validates as one.

        Args:
            value (Union[JsonValue, PackIndexEntry]): The raw input.

        Returns:
            PackIndexEntry: The entry.

        Raises:
            SEPackIndexMatchInvalidEntry: If the value is no valid entry.
        """
        try:
            return PackIndexEntry.model_validate(value)
        except (SEInvalidPackIndexEntryException, ValidationError) as error:
            raise SEPackIndexMatchInvalidEntry("Invalid entry.", "Must be an entry of a pack index.") from error

    @field_validator("index", mode="before")
    def validate_index(cls, value: JsonValue) -> str:
        """Check that ``index`` is a ``<url>@<tag>`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped index.

        Raises:
            SEPackIndexMatchInvalidIndex: If the value is no string, holds whitespace or holds no ``@``.

        Notes:
            - **A value holding ``@`` is never quoted**, since its URL may hold a password.
        """
        text = value.strip() if isinstance(value, str) else ""
        if "@" not in text or re.search(r"\s", text):
            shown = repr(value)
            if isinstance(value, str) and "@" in value:
                shown = "not shown, as it may hold a credential"
            raise SEPackIndexMatchInvalidIndex(f"Invalid index: {shown}.", "Must be <url>@<tag>, without whitespace.")
        return text
