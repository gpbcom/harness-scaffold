from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.enforcer.outcome.exception import (
    SEEnforcerOutcomeInvalidFailed,
    SEEnforcerOutcomeInvalidFiles,
)


class EnforcerOutcome(BaseModel):
    """What one enforcer gave on one file.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        failed (bool): Whether the enforcer failed.
        files (List[str]): The files the enforcer named, with forward slashes and no duplicate.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    failed: bool = Field(default=False, description="Whether the enforcer failed.")
    files: List[str] = Field(default_factory=list, description="The files the enforcer named.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("failed", mode="before")
    def validate_failed(cls, value: JsonValue) -> bool:
        """Check that ``failed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag, ``False`` for ``None``.

        Raises:
            SEEnforcerOutcomeInvalidFailed: If the value is no boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEEnforcerOutcomeInvalidFailed(f"Invalid failed: {value!r}.", "Must be true or false.")

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of non-blank strings, and clean it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The files, stripped, with forward slashes and no duplicate, ``[]`` for ``None``.

        Raises:
            SEEnforcerOutcomeInvalidFiles: If the value is no list or holds a blank or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEEnforcerOutcomeInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of non-blank strings.")
        cleaned = [str(item).strip().replace("\\", "/") for item in value]
        return list(dict.fromkeys(cleaned))

    def names(self, relative: str) -> bool:
        """Tell whether a file is one of those the enforcer named.

        Args:
            relative (str): The file, relative to the repository.

        Returns:
            bool: ``True`` when the file, stripped and with forward slashes, is in ``files``.
        """
        return relative.strip().replace("\\", "/") in self.files
