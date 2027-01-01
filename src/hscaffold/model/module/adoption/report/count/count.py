from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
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
        by_status (List[CountEntry]): The rules per ``ExtractedRuleStatus`` value.
        by_origin (List[CountEntry]): The rules per ``ExtractedRuleOrigin`` value.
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

    by_status: List[CountEntry] = Field(default=[], description="The rules per status.")
    by_origin: List[CountEntry] = Field(default=[], description="The rules per origin.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def found(self) -> int:
        """Return the number of rules found.

        Returns:
            int: The sum of ``by_status``.
        """
        return sum(entry.count for entry in self.by_status)

    @field_validator("by_status", mode="before")
    def validate_by_status(cls, value: Union[JsonValue, List[CountEntry]]) -> List[CountEntry]:
        """Read ``by_status`` from a map of ``ExtractedRuleStatus`` values to counts or from a list.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            List[CountEntry]: The counts, their keys stripped, in their order, empty if None.

        Raises:
            SEReportCountInvalidByStatus: If the value is no map or list, a key is no ``ExtractedRuleStatus``
                value or is given twice, or a count is no integer of at least ``COUNT_MIN``.
        """
        if value is None:
            return []
        refusal = SEReportCountInvalidByStatus(
            f"Invalid by_status: {value!r}.",
            f"Must map ExtractedRuleStatus values to integers of at least {cls.COUNT_MIN}.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "count": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [CountEntry.model_validate(item) for item in items]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        entries = [CountEntry(key=entry.key.strip() or entry.key, count=entry.count) for entry in read]
        names = {entry.key for entry in entries}
        if len(names) != len(entries) or not names <= {member.value for member in ExtractedRuleStatus}:
            raise refusal
        return entries

    @field_validator("by_origin", mode="before")
    def validate_by_origin(cls, value: Union[JsonValue, List[CountEntry]]) -> List[CountEntry]:
        """Read ``by_origin`` from a map of ``ExtractedRuleOrigin`` values to counts or from a list.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            List[CountEntry]: The counts, their keys stripped, in their order, empty if None.

        Raises:
            SEReportCountInvalidByOrigin: If the value is no map or list, a key is no ``ExtractedRuleOrigin``
                value or is given twice, or a count is no integer of at least ``COUNT_MIN``.
        """
        if value is None:
            return []
        refusal = SEReportCountInvalidByOrigin(
            f"Invalid by_origin: {value!r}.",
            f"Must map ExtractedRuleOrigin values to integers of at least {cls.COUNT_MIN}.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "count": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [CountEntry.model_validate(item) for item in items]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        entries = [CountEntry(key=entry.key.strip() or entry.key, count=entry.count) for entry in read]
        names = {entry.key for entry in entries}
        if len(names) != len(entries) or not names <= {member.value for member in ExtractedRuleOrigin}:
            raise refusal
        return entries

    @field_serializer("by_status")
    def serialize_by_status(self, by_status: List[CountEntry]) -> Dict[str, int]:
        """Write ``by_status`` back as the mapping of status to count.

        Args:
            by_status (List[CountEntry]): The counts.

        Returns:
            Dict[str, int]: The mapping, in the list's order.
        """
        return {entry.key: entry.count for entry in by_status}

    @field_serializer("by_origin")
    def serialize_by_origin(self, by_origin: List[CountEntry]) -> Dict[str, int]:
        """Write ``by_origin`` back as the mapping of origin to count.

        Args:
            by_origin (List[CountEntry]): The counts.

        Returns:
            Dict[str, int]: The mapping, in the list's order.
        """
        return {entry.key: entry.count for entry in by_origin}
