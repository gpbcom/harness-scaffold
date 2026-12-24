from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.pypi.header.exception import (
    SEMetadataHeaderInvalidName,
    SEMetadataHeaderInvalidValues,
)


class MetadataHeader(BaseModel):
    """One header of the core metadata of a distribution, with all its values.

    Attributes:
        NAME (ClassVar[re.Pattern[str]]): Pattern of a header name: no colon and no whitespace.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): The header's name.
        values (List[str]): The header's values, in file order, as read.
    """

    NAME: ClassVar[re.Pattern[str]] = re.compile(r"[^:\s]+")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the header.")
    values: List[str] = Field(description="The values of the header, in file order, as read.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a header name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEMetadataHeaderInvalidName: If the value is not a text without colon or whitespace.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.NAME.fullmatch(text):
                return text
        raise SEMetadataHeaderInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a text with no colon and no whitespace.",
        )

    @field_validator("values", mode="before")
    def validate_values(cls, value: JsonValue) -> List[str]:
        """Check that the values are a list of at least one text.

        Args:
            value (JsonValue): The raw values.

        Returns:
            List[str]: The values, unchanged.

        Raises:
            SEMetadataHeaderInvalidValues: If the value is not a non-empty list of texts.
        """
        if isinstance(value, list) and value:
            texts = [item for item in value if isinstance(item, str)]
            if len(texts) == len(value):
                return texts
        raise SEMetadataHeaderInvalidValues(
            f"Invalid values: {value!r}.",
            "Must be a non-empty list of texts.",
        )
