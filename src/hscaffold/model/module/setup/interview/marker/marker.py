from __future__ import annotations

# Standard library imports
import re

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.marker.exception import (
    SEScanMarkerInvalidFile,
    SEScanMarkerInvalidHarnessKey,
    SEScanMarkerInvalidValue,
)


class ScanMarker(BaseModel):
    """One marker file of an existing project that tells the scan a value of the harness.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        file (str): The marker's path relative to the project, with ``/`` separators.
        harness_key (str): The ``harness.yaml`` key the marker gives a value for.
        value (str): The value the marker gives.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    file: str = Field(description="The marker's path relative to the project, with / separators.")
    harness_key: str = Field(description="The harness.yaml key the marker gives a value for.")
    value: str = Field(description="The value the marker gives.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative path with ``/`` separators, without ``..``, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEScanMarkerInvalidFile: If the value is no string, is empty, is absolute or holds a ``..`` part.
        """
        message = "Must be a relative path with / separators and no empty, . or .. part."
        if not isinstance(value, str) or not value.strip():
            raise SEScanMarkerInvalidFile(f"Invalid file: {value!r}.", message)
        text = value.strip()
        if (
            "\\" in text
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
            or any(part in ("", ".", "..") for part in text.split("/"))
        ):
            raise SEScanMarkerInvalidFile(f"Invalid file: {value!r}.", message)
        return text

    @field_validator("harness_key", mode="before")
    def validate_harness_key(cls, value: JsonValue) -> str:
        """Check that ``harness_key`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEScanMarkerInvalidHarnessKey: If the value is no string, is empty or holds whitespace.
        """
        if not isinstance(value, str) or not value.strip() or re.search(r"\s", value.strip()):
            raise SEScanMarkerInvalidHarnessKey(
                f"Invalid harness_key: {value!r}.", "Must be a non-empty string without whitespace."
            )
        return value.strip()

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that ``value`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped value.

        Raises:
            SEScanMarkerInvalidValue: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScanMarkerInvalidValue(f"Invalid value: {value!r}.", "Must be a non-empty string.")
        return value.strip()
