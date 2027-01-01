from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.item.exception import (
    SEPackItemInvalidFields,
    SEPackItemInvalidKey,
    SEPackItemInvalidOrigin,
)


class PackItem(BaseModel):
    """One keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.

    Attributes:
        key (str): The step name, agent kind or rule ID of the item.
        fields (List[JsonEntry]): The settings of the item, dumped as name to value.
        origin (str): The name of the pack that set the item.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The step name, agent kind or rule ID of the item.")
    fields: List[JsonEntry] = Field(description="The settings of the item.")
    origin: str = Field(description="The name of the pack that set the item.")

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
            SEPackItemInvalidKey: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackItemInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty text.")
        return text

    @field_validator("fields", mode="before", json_schema_input_type=Dict[str, JsonValue])
    def validate_fields(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Check that ``fields`` is a mapping with text keys or a list of entries, each key once.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            List[JsonEntry]: The entries, in the order given.

        Raises:
            SEPackItemInvalidFields: If the value is neither, or a key is given twice.
        """
        refusal = SEPackItemInvalidFields(f"Invalid fields: {value!r}.", "Must be a mapping with text keys.")
        items = [{"key": name, "value": item} for name, item in value.items()] if isinstance(value, dict) else value
        if not isinstance(items, list):
            raise refusal
        try:
            entries = [JsonEntry.model_validate(item) for item in items]
        except (SEInvalidJsonEntryException, ValidationError) as error:
            raise refusal from error
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> str:
        """Check that ``origin`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name of the pack.

        Raises:
            SEPackItemInvalidOrigin: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackItemInvalidOrigin(f"Invalid origin: {value!r}.", "Must be a non-empty text.")
        return text

    @field_serializer("fields")
    def serialize_fields(self, value: List[JsonEntry]) -> Dict[str, JsonValue]:
        """Write ``fields`` back as the mapping of its entries.

        Args:
            value (List[JsonEntry]): The entries.

        Returns:
            Dict[str, JsonValue]: The mapping, in the order of the entries.
        """
        return {entry.key: entry.value for entry in value}
