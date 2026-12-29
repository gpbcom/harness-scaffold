from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.pilot.exception import (
    SEPilotInvalidAreas,
    SEPilotInvalidKind,
    SEPilotInvalidLabel,
    SEPilotInvalidOthers,
    SEPilotInvalidPilot,
)


class Pilot(BaseModel):
    """The pilot ticket of one kind of new area of a phase (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket id, as ``T0.01``.
        KIND_PATTERN (ClassVar[str]): The shape of a kind, kebab-case.
        kind (str): The kind of new area.
        label (str): The label of the kind.
        pilot (str): The id of the pilot ticket.
        areas (List[str]): The new areas of the kind.
        others (List[str]): The ids of the other tickets of the kind.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    KIND_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"

    kind: str = Field(description="The kind of new area.")
    label: str = Field(description="The label of the kind.")
    pilot: str = Field(description="The id of the pilot ticket.")
    areas: List[str] = Field(description="The new areas of the kind.")
    others: List[str] = Field(default=[], description="The ids of the other tickets of the kind.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> str:
        """Check that ``kind`` matches ``KIND_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped kind.

        Raises:
            SEPilotInvalidKind: If the value is no kebab-case string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.KIND_PATTERN, text):
            raise SEPilotInvalidKind(
                f"Invalid kind: {value!r}.",  # noqa: E501
                "Must be a kebab-case name that starts with a letter.",
            )
        return text

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check that ``label`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped label.

        Raises:
            SEPilotInvalidLabel: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPilotInvalidLabel(
                f"Invalid label: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("pilot", mode="before")
    def validate_pilot(cls, value: JsonValue) -> str:
        """Check that ``pilot`` is a ticket id and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPilotInvalidPilot: If the value is no ticket id.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text, re.ASCII):
            raise SEPilotInvalidPilot(
                f"Invalid pilot: {value!r}.",  # noqa: E501
                "Must be a ticket id, as T0.01.",
            )
        return text

    @field_validator("areas", mode="before")
    def validate_areas(cls, value: JsonValue) -> List[str]:
        """Check that ``areas`` is a non-empty list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped areas.

        Raises:
            SEPilotInvalidAreas: If the value is no such list.
        """
        entries = value if isinstance(value, list) else []
        areas = [entry.strip() for entry in entries if isinstance(entry, str) and entry.strip()]
        if not entries or len(areas) != len(entries):
            raise SEPilotInvalidAreas(
                f"Invalid areas: {value!r}.",  # noqa: E501
                "Must be a non-empty list of non-empty strings.",
            )
        return areas

    @field_validator("others", mode="before")
    def validate_others(cls, value: JsonValue) -> List[str]:
        """Check that ``others`` is a list of ticket ids and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids, empty for ``None``.

        Raises:
            SEPilotInvalidOthers: If the value is no list of ticket ids.
        """
        if value is None:
            return []
        entries = value if isinstance(value, list) else []
        items = [entry.strip() for entry in entries if isinstance(entry, str)]
        items = [item for item in items if re.fullmatch(cls.ID_PATTERN, item, re.ASCII)]
        if not isinstance(value, list) or len(items) != len(entries):
            raise SEPilotInvalidOthers(
                f"Invalid others: {value!r}.",  # noqa: E501
                "Must be a list of ticket ids, as T0.01.",
            )
        return items

    @model_validator(mode="after")
    def validate_pilot_apart(self) -> Pilot:  # noqa: N804
        """Check that the pilot is not listed among the others.

        Returns:
            Pilot: The pilot.

        Raises:
            SEPilotInvalidOthers: If ``others`` holds the pilot.
        """
        if self.pilot in self.others:
            raise SEPilotInvalidOthers(
                f"Invalid others: the pilot {self.pilot} is listed.",  # noqa: E501
                "Must list the other tickets only.",
            )
        return self
