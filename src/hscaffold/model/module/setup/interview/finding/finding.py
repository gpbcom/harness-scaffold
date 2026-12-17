from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.finding.exception import (
    SEScanFindingInvalidHarnessKey,
    SEScanFindingInvalidSource,
    SEScanFindingInvalidValue,
)


class ScanFinding(BaseModel):
    """One answer the read-only scan of an existing project proposes, with its source.

    Attributes:
        SOURCE_PATTERN (ClassVar[str]): The pattern of a source, a relative path and an optional line.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        harness_key (str): The ``harness.yaml`` key the finding proposes a value for.
        value (str): The proposed value.
        source (str): Where the scan found it: a relative path with ``/``, optionally followed by ``:<line>``.
    """

    SOURCE_PATTERN: ClassVar[str] = r"^[^\s:\\/][^\s:\\]*(:[0-9]+)?$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    harness_key: str = Field(description="The harness.yaml key the finding proposes a value for.")
    value: str = Field(description="The proposed value.")
    source: str = Field(description="Where the scan found it: a relative path, optionally followed by :<line>.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("harness_key", mode="before")
    def validate_harness_key(cls, value: JsonValue) -> str:
        """Check that ``harness_key`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEScanFindingInvalidHarnessKey: If the value is no string, is empty or holds whitespace.
        """
        if not isinstance(value, str) or not value.strip() or re.search(r"\s", value.strip()):
            raise SEScanFindingInvalidHarnessKey(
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
            SEScanFindingInvalidValue: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScanFindingInvalidValue(f"Invalid value: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a relative path with ``/``, optionally followed by a line, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SEScanFindingInvalidSource: If the value is no string, is empty or is not such a path.
        """
        message = "Must be a relative path with / separators, optionally followed by :<line>."
        if not isinstance(value, str) or not value.strip():
            raise SEScanFindingInvalidSource(f"Invalid source: {value!r}.", message)
        text = value.strip()
        path = text.split(":")[0]
        if not re.match(cls.SOURCE_PATTERN, text) or any(part in ("", ".", "..") for part in path.split("/")):
            raise SEScanFindingInvalidSource(f"Invalid source: {value!r}.", message)
        return text
