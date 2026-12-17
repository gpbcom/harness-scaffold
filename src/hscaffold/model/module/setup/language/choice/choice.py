from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.language.choice.exception import (
    SELanguageChoiceInvalidEntry,
    SELanguageChoiceInvalidId,
    SELanguageChoiceInvalidToolchain,
)


class LanguageChoice(BaseModel):
    """One language the person chose in the wizard, with its toolchain.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        id (str): The id of the language pack.
        toolchain (Optional[str]): The toolchain chosen, or ``None`` for the pack's first declared toolchain.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The id of the language pack.")
    toolchain: Optional[str] = Field(
        default=None, description="The toolchain chosen, or None for the pack's first declared toolchain."
    )

    @model_validator(mode="before")
    def validate_entry(cls, value: JsonValue) -> JsonValue:
        """Turn a bare string into a mapping holding the id.

        Args:
            value (JsonValue): The raw entry.

        Returns:
            JsonValue: The mapping.

        Raises:
            SELanguageChoiceInvalidEntry: If the entry is neither a string nor a mapping.
        """
        if isinstance(value, str):
            return {"id": value}
        if isinstance(value, dict):
            return value
        raise SELanguageChoiceInvalidEntry(f"Invalid entry: {value!r}.", "Must be a language id or a mapping.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SELanguageChoiceInvalidId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELanguageChoiceInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("toolchain", mode="before")
    def validate_toolchain(cls, value: JsonValue) -> Optional[str]:
        """Check that ``toolchain`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped toolchain, or ``None``.

        Raises:
            SELanguageChoiceInvalidToolchain: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELanguageChoiceInvalidToolchain(
                f"Invalid toolchain: {value!r}.", "Must be a non-empty string, or None."
            )
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def entry(self) -> Union[str, Dict[str, str]]:
        """Give the entry of ``languages`` in harness.yaml.

        Returns:
            Union[str, Dict[str, str]]: The id when the toolchain is the default, else ``{id, toolchain}``.
        """
        if self.toolchain is None:
            return self.id
        return {"id": self.id, "toolchain": self.toolchain}
