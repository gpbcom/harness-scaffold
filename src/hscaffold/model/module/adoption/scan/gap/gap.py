from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.exception import (
    SEScanGapInvalidKind,
    SEScanGapInvalidPart,
    SEScanGapInvalidReason,
    SEScanGapInvalidSubject,
)


class ScanGap(BaseModel):
    """One part of the project the scan could not read or did not scan.

    Attributes:
        kind (GapKind): Why the part is missing.
        part (ScanPart): The part of the project concerned.
        subject (str): A path, or the registered name of a pack or an adapter.
        reason (str): Why the subject is missing.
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

    kind: GapKind = Field(description="Why the part is missing.")
    part: ScanPart = Field(description="The part of the project concerned.")
    subject: str = Field(description="A path, or the registered name of a pack or an adapter.")
    reason: str = Field(description="Why the subject is missing.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> GapKind:
        """Check that ``kind`` is a gap kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            GapKind: The kind.

        Raises:
            SEScanGapInvalidKind: If the value is no gap kind.
        """
        if isinstance(value, GapKind):
            return value
        allowed = [kind.value for kind in GapKind]
        if isinstance(value, str) and value.strip() in allowed:
            return GapKind(value.strip())
        raise SEScanGapInvalidKind("Invalid kind.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("part", mode="before")
    def validate_part(cls, value: JsonValue) -> ScanPart:
        """Check that ``part`` is a scan part or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScanPart: The part.

        Raises:
            SEScanGapInvalidPart: If the value is no scan part.
        """
        if isinstance(value, ScanPart):
            return value
        allowed = [part.value for part in ScanPart]
        if isinstance(value, str) and value.strip() in allowed:
            return ScanPart(value.strip())
        raise SEScanGapInvalidPart("Invalid part.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEScanGapInvalidSubject: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScanGapInvalidSubject("Invalid subject.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped reason.

        Raises:
            SEScanGapInvalidReason: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEScanGapInvalidReason("Invalid reason.", "Must be a non-empty string.")
        return value.strip()
