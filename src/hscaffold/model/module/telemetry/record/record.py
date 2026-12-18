from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.telemetry.enums import TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.model.module.telemetry.record.exception import (
    SETelemetryRecordInvalidConsent,
    SETelemetryRecordInvalidEvents,
)


class TelemetryRecord(BaseModel):
    """What the engine keeps on the machine about telemetry.

    Attributes:
        consent (Optional[TelemetryConsent]): The answer of the person, or None while they have not answered.
        events (List[TelemetryEvent]): The events kept, in order.

    Notes:
        - An invalid event of the list raises its own ``SETelemetryEvent`` exception.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    consent: Optional[TelemetryConsent] = Field(
        default=None, description="Whether the person agreed to share usage data, or nothing until they answer."
    )
    events: List[TelemetryEvent] = Field(
        default_factory=list, description="The anonymous usage events kept on this machine, oldest first."
    )

    @field_validator("consent", mode="before")
    def validate_consent(cls, value: JsonValue) -> Optional[TelemetryConsent]:
        """Check the consent, ``None`` meaning no answer yet.

        Args:
            value (JsonValue): A ``TelemetryConsent``, its exact value, or None.

        Returns:
            Optional[TelemetryConsent]: The consent, or None.

        Raises:
            SETelemetryRecordInvalidConsent: If the value is not a consent.
        """
        if value is None:
            return None
        if isinstance(value, TelemetryConsent):
            return value
        if isinstance(value, str) and value in {consent.value for consent in TelemetryConsent}:
            return TelemetryConsent(value)
        raise SETelemetryRecordInvalidConsent(
            "Invalid consent.",
            f"Use one of: {', '.join(consent.value for consent in TelemetryConsent)}.",
        )

    @field_validator("events", mode="before")
    def validate_events(cls, value: JsonValue) -> List[TelemetryEvent]:
        """Check that ``events`` is a list of events, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[TelemetryEvent]: The events.

        Raises:
            SETelemetryRecordInvalidEvents: If the value is not a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SETelemetryRecordInvalidEvents("Invalid events.", "Must be a list of telemetry events.")
        return [TelemetryEvent.model_validate(item) for item in value]
