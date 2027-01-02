from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.ticket.report.exception import (
    SECarryReportInvalidBackupFolder,
    SECarryReportInvalidCarried,
    SECarryReportInvalidDurationMs,
    SECarryReportInvalidSkipped,
)


class CarryReport(BaseModel):
    """The outcome of one applied carry-over (UC-F2-10).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        carried (List[str]): The ids of the tickets this run wrote.
        skipped (List[str]): The ids of the tickets left as they were.
        backup_folder (Optional[str]): The backup folder, relative to the project root, None when nothing was written.
        duration_ms (int): How long the carry-over took, in milliseconds.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    carried: List[str] = Field(default=[], description="The ids of the tickets this run wrote.")
    skipped: List[str] = Field(default=[], description="The ids of the tickets left as they were.")
    backup_folder: Optional[str] = Field(default=None, description="The backup folder, relative to the project root.")
    duration_ms: int = Field(default=0, description="How long the carry-over took, in milliseconds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("carried", mode="before")
    def validate_carried(cls, value: JsonValue) -> List[str]:
        """Check that ``carried`` is a list of non-empty strings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for None.

        Raises:
            SECarryReportInvalidCarried: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECarryReportInvalidCarried(f"Invalid carried: {value!r}.", "Must be a list of non-empty strings.")
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("skipped", mode="before")
    def validate_skipped(cls, value: JsonValue) -> List[str]:
        """Check that ``skipped`` is a list of non-empty strings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for None.

        Raises:
            SECarryReportInvalidSkipped: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECarryReportInvalidSkipped(f"Invalid skipped: {value!r}.", "Must be a list of non-empty strings.")
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("backup_folder", mode="before")
    def validate_backup_folder(cls, value: JsonValue) -> Optional[str]:
        """Check that ``backup_folder`` is ``None`` or a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or None.

        Raises:
            SECarryReportInvalidBackupFolder: If the value is refused.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SECarryReportInvalidBackupFolder(
                f"Invalid backup_folder: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("duration_ms", mode="before")
    def validate_duration_ms(cls, value: JsonValue) -> int:
        """Check that ``duration_ms`` is an integer of 0 or more, and turn ``None`` into 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count, 0 for None.

        Raises:
            SECarryReportInvalidDurationMs: If the value is refused.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SECarryReportInvalidDurationMs(f"Invalid duration_ms: {value!r}.", "Must be an integer of 0 or more.")
        return value
