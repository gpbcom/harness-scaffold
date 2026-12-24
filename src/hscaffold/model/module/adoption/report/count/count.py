from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.report.count.exception import (
    SEReportCountInvalidByOrigin,
    SEReportCountInvalidByStatus,
)
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus


class ReportCount(BaseModel):
    """The number of extracted rules of one adoption, by status and by origin (E-F2-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        COUNT_MIN (ClassVar[int]): The smallest count.
        by_status (Dict[str, int]): The rules per ``ExtractedRuleStatus`` value.
        by_origin (Dict[str, int]): The rules per ``ExtractedRuleOrigin`` value.
    """

    COUNT_MIN: ClassVar[int] = 0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    by_status: Dict[str, int] = Field(default={}, description="The rules per status.")
    by_origin: Dict[str, int] = Field(default={}, description="The rules per origin.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def found(self) -> int:
        """Return the number of rules found.

        Returns:
            int: The sum of ``by_status``.
        """
        return sum(self.by_status.values())

    @field_validator("by_status", mode="before")
    def validate_by_status(cls, value: JsonValue) -> Dict[str, int]:
        """Check that ``by_status`` maps ``ExtractedRuleStatus`` values to counts, and turn ``None`` into an empty map.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, int]: The counts, their keys stripped.

        Raises:
            SEReportCountInvalidByStatus: If the value is no map, a key is no ``ExtractedRuleStatus``
                value or is given twice, or a count is no integer of at least ``COUNT_MIN``.
        """
        if value is None:
            return {}
        counts: Dict[str, int] = {}
        for key, count in value.items() if isinstance(value, dict) else [("", value)]:
            name = key.strip()
            if (
                name not in [member.value for member in ExtractedRuleStatus]
                or name in counts
                or isinstance(count, bool)
                or not isinstance(count, int)
                or count < cls.COUNT_MIN
            ):
                raise SEReportCountInvalidByStatus(
                    f"Invalid by_status: {value!r}.",
                    f"Must map ExtractedRuleStatus values to integers of at least {cls.COUNT_MIN}.",
                )
            counts[name] = count
        return counts

    @field_validator("by_origin", mode="before")
    def validate_by_origin(cls, value: JsonValue) -> Dict[str, int]:
        """Check that ``by_origin`` maps ``ExtractedRuleOrigin`` values to counts, and turn ``None`` into an empty map.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, int]: The counts, their keys stripped.

        Raises:
            SEReportCountInvalidByOrigin: If the value is no map, a key is no ``ExtractedRuleOrigin``
                value or is given twice, or a count is no integer of at least ``COUNT_MIN``.
        """
        if value is None:
            return {}
        counts: Dict[str, int] = {}
        for key, count in value.items() if isinstance(value, dict) else [("", value)]:
            name = key.strip()
            if (
                name not in [member.value for member in ExtractedRuleOrigin]
                or name in counts
                or isinstance(count, bool)
                or not isinstance(count, int)
                or count < cls.COUNT_MIN
            ):
                raise SEReportCountInvalidByOrigin(
                    f"Invalid by_origin: {value!r}.",
                    f"Must map ExtractedRuleOrigin values to integers of at least {cls.COUNT_MIN}.",
                )
            counts[name] = count
        return counts
