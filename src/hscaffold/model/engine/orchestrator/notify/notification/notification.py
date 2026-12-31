from __future__ import annotations

# Standard library imports
from datetime import datetime
from re import fullmatch
from typing import ClassVar, Optional, Union
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.notification.exception import (
    SENotificationInvalidAddress,
    SENotificationInvalidEvent,
    SENotificationInvalidId,
    SENotificationInvalidPullRequest,
    SENotificationInvalidSummary,
    SENotificationInvalidText,
    SENotificationInvalidTime,
)


class Notification(BaseModel):
    """What the engine tells the person at a moment of a ticket or a run.

    Attributes:
        ID_PATTERN (ClassVar[str]): The shape of an id, 16 lowercase hexadecimal characters.
        SUMMARY_MAX (ClassVar[int]): The most characters of a summary.
        id (str): The id of the notification.
        event (NotifyEvent): The moment that needs the person.
        project (str): The project.
        ticket (Optional[str]): The ticket's ID.
        pull_request (Optional[int]): The number of the pull request.
        address (Optional[str]): The address to open.
        skill (Optional[str]): The command skill to call.
        hint (Optional[str]): A command the person may use.
        summary (str): What happened, written by the engine.
        time (datetime): When it happened, with its time zone.
    """

    ID_PATTERN: ClassVar[str] = r"[0-9a-f]{16}"
    SUMMARY_MAX: ClassVar[int] = 200

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    id: str = Field(description="The id of the notification, 16 lowercase hexadecimal characters.")
    event: NotifyEvent = Field(description="The moment that needs the person.")
    project: str = Field(description="The project.")
    ticket: Optional[str] = Field(default=None, description="The ticket's ID.")
    pull_request: Optional[int] = Field(default=None, description="The number of the pull request, from 1.")
    address: Optional[str] = Field(default=None, description="The address to open, an http or https URL.")
    skill: Optional[str] = Field(default=None, description="The command skill to call.")
    hint: Optional[str] = Field(default=None, description="A command the person may use.")
    summary: str = Field(description="What happened, written by the engine.")
    time: datetime = Field(description="When it happened, with its time zone.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: Optional[JsonValue]) -> str:
        """Check that the id has the shape of ``ID_PATTERN``.

        Args:
            value (Optional[JsonValue]): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SENotificationInvalidId: If the value has not that shape.
        """
        if not isinstance(value, str) or not fullmatch(cls.ID_PATTERN, value.strip()):
            raise SENotificationInvalidId(
                f"Invalid id: {value!r}.",
                "Must be 16 lowercase hexadecimal characters.",
            )
        return value.strip()

    @field_validator("event", mode="before")
    def validate_event(cls, value: Optional[JsonValue]) -> NotifyEvent:
        """Check that the event is a ``NotifyEvent`` or its string value.

        Args:
            value (Optional[JsonValue]): The raw event.

        Returns:
            NotifyEvent: The event.

        Raises:
            SENotificationInvalidEvent: If the value is not an event.
        """
        if isinstance(value, str) and value in {event.value for event in NotifyEvent}:
            return NotifyEvent(value)
        raise SENotificationInvalidEvent(
            f"Invalid event: {value!r}.",
            f"Must be one of {', '.join(event.value for event in NotifyEvent)}.",
        )

    @field_validator("project", mode="before")
    def validate_project(cls, value: Optional[JsonValue]) -> str:
        """Check that the project is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw project.

        Returns:
            str: The stripped project.

        Raises:
            SENotificationInvalidText: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SENotificationInvalidText(
                f"Invalid project: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("ticket", "skill", "hint", mode="before")
    def validate_text(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that an optional text is ``None`` or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw text.

        Returns:
            Optional[str]: The stripped text.

        Raises:
            SENotificationInvalidText: If the value is neither.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotificationInvalidText(
                f"Invalid text: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()

    @field_validator("pull_request", mode="before")
    def validate_pull_request(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the pull request is ``None`` or an integer of at least 1.

        Args:
            value (Optional[JsonValue]): The raw number.

        Returns:
            Optional[int]: The number.

        Raises:
            SENotificationInvalidPullRequest: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SENotificationInvalidPullRequest(
                f"Invalid pull_request: {value!r}.",
                "Must be None or an integer of at least 1.",
            )
        return value

    @field_validator("address", mode="before")
    def validate_address(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the address is ``None`` or an http or https URL with a host.

        Args:
            value (Optional[JsonValue]): The raw address.

        Returns:
            Optional[str]: The stripped address.

        Raises:
            SENotificationInvalidAddress: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, str):
            parts = urlsplit(value.strip())
            if parts.scheme in ("http", "https") and parts.netloc:
                return value.strip()
        raise SENotificationInvalidAddress(
            f"Invalid address: {value!r}.",
            "Must be an http or https URL.",
        )

    @field_validator("summary", mode="before")
    def validate_summary(cls, value: Optional[JsonValue]) -> str:
        """Check that the summary is a non-empty string of at most ``SUMMARY_MAX`` characters.

        Args:
            value (Optional[JsonValue]): The raw summary.

        Returns:
            str: The stripped summary.

        Raises:
            SENotificationInvalidSummary: If the value is not such a string.
        """
        if not isinstance(value, str) or not 0 < len(value.strip()) <= cls.SUMMARY_MAX:
            raise SENotificationInvalidSummary(
                f"Invalid summary: {value!r}.",
                f"Must be a non-empty string of at most {cls.SUMMARY_MAX} characters.",
            )
        return value.strip()

    @field_validator("time", mode="before")
    def validate_time(cls, value: Optional[Union[JsonValue, datetime]]) -> datetime:
        """Check that the time is a datetime, or its ISO 8601 text, with a time zone.

        Args:
            value (Optional[Union[JsonValue, datetime]]): The raw time.

        Returns:
            datetime: The time.

        Raises:
            SENotificationInvalidTime: If the value is not such a time.
        """
        moment = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SENotificationInvalidTime(
                    f"Invalid time: {value!r}.",
                    "Must be an ISO 8601 time.",
                ) from error
        if not isinstance(moment, datetime) or moment.utcoffset() is None:
            raise SENotificationInvalidTime(
                f"Invalid time: {value!r}.",
                "Must be a time with its time zone.",
            )
        return moment

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_json(self) -> str:
        """Write the notification as the compact JSON the engine sends.

        Returns:
            str: The JSON, with kebab-case keys and the time in ISO 8601.
        """
        return self.model_dump_json()
