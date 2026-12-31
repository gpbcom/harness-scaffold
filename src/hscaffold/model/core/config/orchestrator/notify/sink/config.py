from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent, NotifySinkKind
from hscaffold.model.core.config.orchestrator.notify.sink.exception import (
    SENotifySinkConfigInvalidCommand,
    SENotifySinkConfigInvalidEvents,
    SENotifySinkConfigInvalidKind,
    SENotifySinkConfigInvalidUrlKey,
    SENotifySinkConfigKindMismatch,
)


class NotifySinkConfig(HarnessSection):
    """One sink of ``orchestrator.notify``, a command or a webhook, and the events it is told.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of one sink, ``orchestrator.notify.sinks[]``.
        KEY_PATTERN (ClassVar[str]): The regular expression of a keyring entry name, in kebab-case.
        kind (NotifySinkKind): The way the sink tells the person.
        command (Optional[List[str]]): The program and its arguments of a command sink, in which ``{summary}``,
            ``{event}`` and ``{ticket}`` are placeholders the sink fills in.
        url_key (Optional[str]): The name of the keyring entry that holds the address of a webhook sink.
        events (List[NotifyEvent]): The events the sink is told, each once.
    """

    SECTION: ClassVar[str] = "orchestrator.notify.sinks[]"
    KEY_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    kind: NotifySinkKind = Field(description="The way the sink tells the person.")
    command: Optional[List[str]] = Field(default=None, description="The program and arguments of a command sink.")
    url_key: Optional[str] = Field(default=None, description="The keyring entry of a webhook sink's address.")
    events: List[NotifyEvent] = Field(description="The events the sink is told, each once.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> NotifySinkKind:
        """Check the kind of the sink.

        Args:
            value (JsonValue): The raw value.

        Returns:
            NotifySinkKind: The kind.

        Raises:
            SENotifySinkConfigInvalidKind: If it is not a sink kind.
        """
        if isinstance(value, str) and value in [kind.value for kind in NotifySinkKind]:
            return NotifySinkKind(value)
        raise SENotifySinkConfigInvalidKind(
            f"Invalid {cls.SECTION}.kind: a value of type {type(value).__name__} that is no sink kind.",
            "Must be command or webhook.",
        )

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[List[str]]:
        """Check the command of the sink.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[List[str]]: ``None`` for ``None``, else the list with each string stripped.

        Raises:
            SENotifySinkConfigInvalidCommand: If it is not a non-empty list of non-empty strings.

        Notes:
            - The command is never quoted, since an argument may be a secret.
        """
        if value is None:
            return None
        if isinstance(value, list) and value and all(isinstance(part, str) and part.strip() for part in value):
            return [str(part).strip() for part in value]
        raise SENotifySinkConfigInvalidCommand(
            f"Invalid {cls.SECTION}.command.",
            "Must be a non-empty list of non-empty strings, such as [notify-send, '{summary}'].",
        )

    @field_validator("url_key", mode="before")
    def validate_url_key(cls, value: JsonValue) -> Optional[str]:
        """Check the name of the keyring entry that holds the address.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[str]: ``None`` for ``None``, else the name stripped.

        Raises:
            SENotifySinkConfigInvalidUrlKey: If it is not a kebab-case name.

        Notes:
            - **The value is never quoted**, since an address written here by mistake is a credential.
        """
        if value is None:
            return None
        if isinstance(value, str) and re.fullmatch(cls.KEY_PATTERN, value.strip()):
            return value.strip()
        raise SENotifySinkConfigInvalidUrlKey(
            f"Invalid {cls.SECTION}.url-key.",
            "Must be the kebab-case name of a keyring entry, never an address.",
        )

    @field_validator("events", mode="before")
    def validate_events(cls, value: JsonValue) -> List[NotifyEvent]:
        """Check the events of the sink.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[NotifyEvent]: The events, in the order written.

        Raises:
            SENotifySinkConfigInvalidEvents: If it is not a non-empty list of notify events, each once.
        """
        names: List[str] = [event.value for event in NotifyEvent]
        if (
            isinstance(value, list)
            and value
            and all(isinstance(item, str) and item in names for item in value)
            and len({str(item) for item in value}) == len(value)
        ):
            return [NotifyEvent(str(item)) for item in value]
        raise SENotifySinkConfigInvalidEvents(
            f"Invalid {cls.SECTION}.events.",
            f"Must be a non-empty list, each event once, of {', '.join(names)}.",
        )

    @model_validator(mode="after")
    def validate_kind_keys(self) -> NotifySinkConfig:  # noqa: N804
        """Check that the keys of the sink match its kind.

        Returns:
            NotifySinkConfig: The model, unchanged.

        Raises:
            SENotifySinkConfigKindMismatch: If a command sink has no command or has a url-key, or a webhook sink has
                no url-key or has a command.
        """
        match self.kind:
            case NotifySinkKind.COMMAND:
                matches = self.command is not None and self.url_key is None
                action = "Give a command sink a command and no url-key."
            case NotifySinkKind.WEBHOOK:
                matches = self.url_key is not None and self.command is None
                action = "Give a webhook sink a url-key and no command."
        if matches:
            return self
        raise SENotifySinkConfigKindMismatch(
            f"Invalid {self.SECTION}: its keys do not match the kind {self.kind.value}.", action
        )

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the sink, leaving out the keys of the other kind.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without ``command`` and ``url-key`` while they are ``None``.
        """
        data = handler(self)
        omitted = ("command", "url-key")
        return {key: item for key, item in data.items() if item is not None or key not in omitted}

    ############################
    # Publicly Exposed Methods #
    ############################

    def accepts(self, event: NotifyEvent) -> bool:
        """Tell whether the sink is told one event.

        Args:
            event (NotifyEvent): The event.

        Returns:
            bool: Whether the event is in ``events``.
        """
        return event in self.events
