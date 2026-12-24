from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.language.toolchain.exception import (
    SEPackToolchainsInvalidPackId,
    SEPackToolchainsInvalidToolchains,
)


class PackToolchains(BaseModel):
    """The toolchains one language pack declares, its default first.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        pack_id (str): The id of the language pack.
        toolchains (List[str]): The toolchains of the pack, its default first.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pack_id: str = Field(description="The id of the language pack.")
    toolchains: List[str] = Field(description="The toolchains of the pack, its default first.")

    @field_validator("pack_id", mode="before")
    def validate_pack_id(cls, value: JsonValue) -> str:
        """Check that ``pack_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPackToolchainsInvalidPackId: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackToolchainsInvalidPackId(f"Invalid pack_id: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("toolchains", mode="before")
    def validate_toolchains(cls, value: JsonValue) -> List[str]:
        """Check that ``toolchains`` is a non-empty list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw list or tuple.

        Returns:
            List[str]: The stripped toolchains, in order.

        Raises:
            SEPackToolchainsInvalidToolchains: If the value is no such list.
        """
        if isinstance(value, (list, tuple)):
            names = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if names and len(names) == len(value):
                return names
        raise SEPackToolchainsInvalidToolchains(
            f"Invalid toolchains: {value!r}.", "Must be a non-empty list of non-empty strings."
        )
