from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.policy.exception import (
    SELayerPolicyInvalidAppendable,
    SELayerPolicyInvalidOperations,
    SELayerPolicyInvalidProtected,
    SELayerPolicyInvalidSettings,
)


class LayerPolicy(BaseModel):
    """What an extension of one kind of pack may change.

    Attributes:
        operations (List[LayerOperation]): The operations an extension may use.
        settings (List[str]): The fields a ``change`` may set, empty for any.
        appendable (List[str]): The fields an ``append`` may extend.
        protected (List[str]): The keys no ``remove``, ``off`` or ``replace`` may touch, the person's controls.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    operations: List[LayerOperation] = Field(description="The operations an extension may use.")
    settings: List[str] = Field(default_factory=list, description="The fields a change may set, empty for any.")
    appendable: List[str] = Field(default_factory=list, description="The fields an append may extend.")
    protected: List[str] = Field(default_factory=list, description="The keys no remove, off or replace may touch.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("operations", mode="before")
    def validate_operations(cls, value: JsonValue) -> List[LayerOperation]:
        """Check that ``operations`` is a non-empty list of operations or their values.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[LayerOperation]: The operations.

        Raises:
            SELayerPolicyInvalidOperations: If the value is no list, is empty or holds no operation.
        """
        allowed: List[str] = [operation.value for operation in LayerOperation]
        if not isinstance(value, list) or not value or not all(entry in allowed for entry in value):
            raise SELayerPolicyInvalidOperations(
                f"Invalid operations: {value!r}.", f"Must be a non-empty list among {', '.join(allowed)}."
            )
        return [LayerOperation(str(entry)) for entry in value]

    @field_validator("settings", "appendable", "protected", mode="before")
    def validate_texts(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a field is a list of non-empty texts and strip them.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field validated.

        Returns:
            List[str]: The stripped texts, empty for ``None``.

        Raises:
            SELayerPolicyInvalidAppendable: If ``appendable`` is no list of non-empty texts.
            SELayerPolicyInvalidProtected: If ``protected`` is no list of non-empty texts.
            SELayerPolicyInvalidSettings: If ``settings`` is no list of non-empty texts.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(entry, str) and entry.strip() for entry in value):
            return [str(entry).strip() for entry in value]
        cause = f"Invalid {info.field_name}: {value!r}."
        action = "Must be a list of non-empty texts."
        if info.field_name == "appendable":
            raise SELayerPolicyInvalidAppendable(cause, action)
        if info.field_name == "protected":
            raise SELayerPolicyInvalidProtected(cause, action)
        raise SELayerPolicyInvalidSettings(cause, action)

    def allows(self, operation: LayerOperation) -> bool:
        """Check that an extension may use an operation.

        Args:
            operation (LayerOperation): The operation asked.

        Returns:
            bool: ``True`` when ``operations`` holds it.
        """
        return operation in self.operations
