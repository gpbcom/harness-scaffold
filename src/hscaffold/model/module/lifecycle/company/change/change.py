from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.lifecycle.company.change.exception import (
    SECompanyChangeInvalidCurrent,
    SECompanyChangeInvalidFiles,
    SECompanyChangeInvalidKeys,
    SECompanyChangeInvalidOffered,
    SECompanyChangeInvalidSource,
)


class CompanyChange(BaseModel):
    """What moving a project from its pinned company configuration to an offered one changes.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        source (str): The company URL.
        current (str): The pinned version.
        offered (str): The version offered.
        keys (List[str]): The dotted resolved key paths whose value changes, sorted and unique.
        files (List[str]): The POSIX override targets added, changed or removed, sorted and unique.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    source: str = Field(description="The company URL.")
    current: str = Field(description="The pinned version.")
    offered: str = Field(description="The version offered.")
    keys: List[str] = Field(default=[], description="The dotted resolved key paths whose value changes.")
    files: List[str] = Field(default=[], description="The POSIX override targets added, changed or removed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def empty(self) -> bool:
        """Tell whether no key and no file changes.

        Returns:
            bool: ``True`` when ``keys`` and ``files`` are both empty.
        """
        return not self.keys and not self.files

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECompanyChangeInvalidSource: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECompanyChangeInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("current", mode="before")
    def validate_current(cls, value: JsonValue) -> str:
        """Check that ``current`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECompanyChangeInvalidCurrent: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECompanyChangeInvalidCurrent(f"Invalid current: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("offered", mode="before")
    def validate_offered(cls, value: JsonValue) -> str:
        """Check that ``offered`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECompanyChangeInvalidOffered: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECompanyChangeInvalidOffered(f"Invalid offered: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("keys", mode="before")
    def validate_keys(cls, value: JsonValue) -> List[str]:
        """Check that ``keys`` is a list of non-empty strings, stripped, sorted and without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted items, ``[]`` for ``None``.

        Raises:
            SECompanyChangeInvalidKeys: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECompanyChangeInvalidKeys(f"Invalid keys: {value!r}.", "Must be a list of non-empty strings.")
        return sorted({str(item).strip() for item in value})

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of non-empty strings, stripped, sorted and without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted items, ``[]`` for ``None``.

        Raises:
            SECompanyChangeInvalidFiles: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECompanyChangeInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of non-empty strings.")
        return sorted({str(item).strip() for item in value})
