from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.workflow.change.exception import (
    SEPackChangeInvalidCurrent,
    SEPackChangeInvalidDifferences,
    SEPackChangeInvalidPreview,
    SEPackChangeMismatch,
)


class PackChange(BaseModel):
    """One pack update offered, beside the pin in force now.

    Attributes:
        preview (PackPreview): The fetched pack offered.
        current (PackPin): The pin in force now.
        differences (List[str]): What the offered pack changes, one line each.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    preview: PackPreview = Field(description="The fetched pack offered.")
    current: PackPin = Field(description="The pin in force now.")
    differences: List[str] = Field(default_factory=list, description="What the offered pack changes, one line each.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("preview", mode="before")
    def validate_preview(cls, value: JsonValue) -> PackPreview:
        """Check that ``preview`` is a preview or a mapping that validates as one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackPreview: The preview.

        Raises:
            SEPackChangeInvalidPreview: If the value is neither.
        """
        if isinstance(value, PackPreview):
            return value
        if isinstance(value, dict):
            return PackPreview.model_validate(value)
        raise SEPackChangeInvalidPreview(f"Invalid preview: {value!r}.", "Must be the preview of a fetched pack.")

    @field_validator("current", mode="before")
    def validate_current(cls, value: JsonValue) -> PackPin:
        """Check that ``current`` is a pin or a mapping that validates as one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackPin: The pin.

        Raises:
            SEPackChangeInvalidCurrent: If the value is neither.
        """
        if isinstance(value, PackPin):
            return value
        if isinstance(value, dict):
            return PackPin.model_validate(value)
        raise SEPackChangeInvalidCurrent(f"Invalid current: {value!r}.", "Must be a pinned pack.")

    @field_validator("differences", mode="before")
    def validate_differences(cls, value: JsonValue) -> List[str]:
        """Check that ``differences`` is a list of non-empty texts and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts, empty for ``None``.

        Raises:
            SEPackChangeInvalidDifferences: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEPackChangeInvalidDifferences(
                f"Invalid differences: {value!r}.", "Must be a list of non-empty texts."
            )
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_change(self) -> PackChange:  # noqa: N804
        """Check that the offered pack is the one the current pin holds.

        Returns:
            PackChange: The change.

        Raises:
            SEPackChangeMismatch: If the kind or the name of the two differ.
        """
        offered = self.preview.pin
        if offered.kind != self.current.kind or offered.name != self.current.name:
            raise SEPackChangeMismatch(
                f"Invalid preview: it offers the {offered.kind.value} pack {offered.name!r}.",
                f"Must be the {self.current.kind.value} pack {self.current.name!r} of the current pin.",
            )
        return self
