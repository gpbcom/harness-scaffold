from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.winget.file.exception import SEWingetFileInvalidName, SEWingetFileInvalidText


class WingetFile(BaseModel):
    """One manifest file of the winget package.

    Attributes:
        NAME (ClassVar[re.Pattern[str]]): Pattern of a manifest file name, without a folder.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): File name of the manifest.
        text (str): YAML text of the manifest, kept byte for byte.
    """

    NAME: ClassVar[re.Pattern[str]] = re.compile(r"[^/\\]*\.yaml")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The file name of the manifest.")
    text: str = Field(description="The YAML text of the manifest.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a ``.yaml`` file name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEWingetFileInvalidName: If the value is not a manifest name.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.NAME.fullmatch(text):
                return text
        raise SEWingetFileInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a file name ending in .yaml.",
        )

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that the text is not empty.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The text, unchanged.

        Raises:
            SEWingetFileInvalidText: If the value is not a text with a character.
        """
        if isinstance(value, str) and value:
            return value
        raise SEWingetFileInvalidText(
            f"Invalid text: {value!r}.",
            "Must be a non-empty string.",
        )
