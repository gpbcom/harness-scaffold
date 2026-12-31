from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.layer.overlap.exception import (
    SEPackOverlapInvalidKey,
    SEPackOverlapInvalidSetting,
)


class PackOverlap(BaseModel):
    """A change of the extension and a change of the base on one setting of one item.

    Attributes:
        WHOLE (ClassVar[str]): The setting of an overlap on the whole item.
        key (str): The key of the item.
        setting (str): The field both changed, or ``WHOLE``.
        base (JsonValue): The value in the base the extension was made against.
        extension (JsonValue): The extension's value.
        offered (JsonValue): The new base's value.
    """

    WHOLE: ClassVar[str] = "*"

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The key of the item.")
    setting: str = Field(description="The field both changed, or * for the whole item.")
    base: JsonValue = Field(default=None, description="The value in the base the extension was made against.")
    extension: JsonValue = Field(default=None, description="The extension's value.")
    offered: JsonValue = Field(default=None, description="The new base's value.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEPackOverlapInvalidKey: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackOverlapInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty text.")
        return text

    @field_validator("setting", mode="before")
    def validate_setting(cls, value: JsonValue) -> str:
        """Check that ``setting`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped setting.

        Raises:
            SEPackOverlapInvalidSetting: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackOverlapInvalidSetting(f"Invalid setting: {value!r}.", "Must be a non-empty text.")
        return text
