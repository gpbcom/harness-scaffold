from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.target.exception import (
    SEOverrideTargetInvalidLayers,
    SEOverrideTargetInvalidPath,
)


class OverrideTarget(BaseModel):
    """The override files merged into one target.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        path (str): The target path the override files were merged into.
        layers (List[OverrideLayer]): The override files merged into the target, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The target path the override files were merged into.")
    layers: List[OverrideLayer] = Field(default=[], description="The override files merged into the target, in order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEOverrideTargetInvalidPath: If the value is no string or is empty once stripped.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEOverrideTargetInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("layers", mode="before")
    def validate_layers(cls, value: Union[JsonValue, List[OverrideLayer]]) -> List[OverrideLayer]:
        """Check that ``layers`` is a list of override layers or of their mappings.

        Args:
            value (Union[JsonValue, List[OverrideLayer]]): The raw input.

        Returns:
            List[OverrideLayer]: The layers, in their order, ``[]`` for ``None``.

        Raises:
            SEOverrideTargetInvalidLayers: If the value is no list of layers or mappings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (OverrideLayer, dict)) for item in value):
            raise SEOverrideTargetInvalidLayers(f"Invalid layers: {value!r}.", "Must be a list of override layers.")
        return [OverrideLayer.model_validate(item) for item in value]
