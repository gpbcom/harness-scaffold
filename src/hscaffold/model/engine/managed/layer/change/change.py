from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.change.exception import (
    SELayerChangeInvalidAfter,
    SELayerChangeInvalidFields,
    SELayerChangeInvalidKey,
    SELayerChangeInvalidOperation,
    SELayerChangeInvalidReason,
)
from hscaffold.model.engine.managed.layer.enums import LayerOperation


class LayerChange(BaseModel):
    """One change an extension makes to its base.

    Attributes:
        operation (LayerOperation): What the change does.
        key (str): The step name, agent kind or rule ID changed.
        after (Optional[str]): For ``add``, the key the new item follows, ``None`` for the end.
        fields (List[JsonEntry]): The fields written by ``add``, ``replace``, ``change`` and ``append``, dumped as
            name to value.
        reason (Optional[str]): For ``off``, why the item is switched off.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    operation: LayerOperation = Field(description="What the change does.")
    key: str = Field(description="The step name, agent kind or rule ID changed.")
    after: Optional[str] = Field(default=None, description="For add, the key the new item follows, or none.")
    fields: List[JsonEntry] = Field(default_factory=list, description="The fields the change writes.")
    reason: Optional[str] = Field(default=None, description="For off, why the item is switched off.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("operation", mode="before")
    def validate_operation(cls, value: JsonValue) -> LayerOperation:
        """Check that ``operation`` is an operation or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            LayerOperation: The operation.

        Raises:
            SELayerChangeInvalidOperation: If the value is no operation.
        """
        if isinstance(value, LayerOperation):
            return value
        allowed: List[str] = [operation.value for operation in LayerOperation]
        if isinstance(value, str) and value in allowed:
            return LayerOperation(value)
        raise SELayerChangeInvalidOperation(f"Invalid operation: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SELayerChangeInvalidKey: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELayerChangeInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty text.")
        return text

    @field_validator("after", mode="before")
    def validate_after(cls, value: JsonValue) -> Optional[str]:
        """Check that ``after`` is empty or a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped key, or ``None``.

        Raises:
            SELayerChangeInvalidAfter: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELayerChangeInvalidAfter(f"Invalid after: {value!r}.", "Must be a non-empty text.")
        return text

    @field_validator("fields", mode="before", json_schema_input_type=Dict[str, JsonValue])
    def validate_fields(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Check that ``fields`` is a mapping with text keys or a list of entries, each key once.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw input.

        Returns:
            List[JsonEntry]: The entries, in the order given, empty for ``None``.

        Raises:
            SELayerChangeInvalidFields: If the value is neither, or a key is given twice.
        """
        if value is None:
            return []
        refusal = SELayerChangeInvalidFields(f"Invalid fields: {value!r}.", "Must be a mapping with text keys.")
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

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is empty or a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SELayerChangeInvalidReason: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELayerChangeInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty text.")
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

    @model_validator(mode="after")
    def validate_rules(self) -> LayerChange:  # noqa: N804
        """Check that ``after``, ``fields`` and ``reason`` suit the operation.

        Returns:
            LayerChange: The change.

        Raises:
            SELayerChangeInvalidAfter: If ``after`` is set on an operation other than ``add``.
            SELayerChangeInvalidFields: If ``fields`` is empty on a writing operation, or filled on another one.
            SELayerChangeInvalidReason: If ``reason`` is missing on ``off``, or set on another operation.
        """
        if self.after is not None and self.operation is not LayerOperation.ADD:
            raise SELayerChangeInvalidAfter(f"Invalid after: {self.after!r}.", "Must be empty unless the change adds.")
        match self.operation:
            case LayerOperation.REMOVE | LayerOperation.OFF:
                if self.fields:
                    raise SELayerChangeInvalidFields(
                        f"Invalid fields: {self.serialize_fields(self.fields)!r}.",  # noqa: E501
                        f"Must be empty for {self.operation.value}.",
                    )
            case LayerOperation.ADD | LayerOperation.APPEND | LayerOperation.CHANGE | LayerOperation.REPLACE:
                if not self.fields:
                    raise SELayerChangeInvalidFields(
                        f"Invalid fields: {self.serialize_fields(self.fields)!r}.",  # noqa: E501
                        f"Must not be empty for {self.operation.value}.",
                    )
        if (self.reason is None) is (self.operation is LayerOperation.OFF):
            raise SELayerChangeInvalidReason(
                f"Invalid reason: {self.reason!r}.", "Must be given for off, and only for off."
            )
        return self
