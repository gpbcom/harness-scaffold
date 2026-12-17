from __future__ import annotations

# Standard library imports
from pathlib import Path, PurePosixPath
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.exception import (
    SEPackPreviewInvalidCheckout,
    SEPackPreviewInvalidFiles,
    SEPackPreviewInvalidPin,
)


class PackPreview(BaseModel):
    """What a fetched pack would install, shown before the person confirms.

    Attributes:
        pin (PackPin): The pin the pack would be locked at.
        files (List[str]): The POSIX paths, relative to the pack root, the pack would install, sorted and unique.
        checkout (Path): The temporary folder holding the fetched pack.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    pin: PackPin = Field(description="The pin the pack would be locked at.")
    files: List[str] = Field(description="The files the pack would install, relative to the pack root.")
    checkout: Path = Field(description="The temporary folder holding the fetched pack.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("pin", mode="before")
    def validate_pin(cls, value: JsonValue) -> PackPin:
        """Check that ``pin`` is a pin or a mapping that validates as one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackPin: The pin.

        Raises:
            SEPackPreviewInvalidPin: If the value is neither.
        """
        if isinstance(value, PackPin):
            return value
        if isinstance(value, dict):
            return PackPin.model_validate(value)
        raise SEPackPreviewInvalidPin(f"Invalid pin: {value!r}.", "Must be a pinned pack.")

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` holds relative POSIX paths, then sort them and drop the duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted, unique paths.

        Raises:
            SEPackPreviewInvalidFiles: If the value is no non-empty list of relative paths.
        """
        error = SEPackPreviewInvalidFiles(
            f"Invalid files: {value!r}.",
            "Must be a non-empty list of paths relative to the pack root, with no .. part.",
        )
        if not isinstance(value, (list, tuple)) or not value:
            raise error
        for item in value:
            if not isinstance(item, str) or not item.strip() or item.startswith("/"):
                raise error
            if ".." in PurePosixPath(item).parts:
                raise error
        return sorted({str(item) for item in value})

    @field_validator("checkout", mode="before")
    def validate_checkout(cls, value: JsonValue) -> Path:
        """Check that ``checkout`` is a non-empty path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Path: The folder.

        Raises:
            SEPackPreviewInvalidCheckout: If the value is neither a non-empty string nor a path.
        """
        if isinstance(value, Path):
            return value
        if isinstance(value, str) and value.strip():
            return Path(value.strip())
        raise SEPackPreviewInvalidCheckout(f"Invalid checkout: {value!r}.", "Must be a non-empty folder path.")
