from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.exception import SEOrchestratorNotifyConfigInvalidSinks
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig


class OrchestratorNotifyConfig(HarnessSection):
    """The ``orchestrator.notify`` section of harness.yaml, the sinks that tell the person.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``orchestrator.notify``.
        TIMEOUT_S (ClassVar[int]): The most a sink is waited for, in seconds.
        sinks (List[NotifySinkConfig]): The sinks, at least one.
    """

    SECTION: ClassVar[str] = "orchestrator.notify"
    TIMEOUT_S: ClassVar[int] = 10

    sinks: List[NotifySinkConfig] = Field(description="The sinks the engine tells the person through.")

    @field_validator("sinks", mode="before")
    def validate_sinks(
        cls, value: Union[JsonValue, List[NotifySinkConfig]]
    ) -> Union[JsonValue, List[NotifySinkConfig]]:
        """Check that the sinks are a non-empty list, whose items their own model then checks.

        Args:
            value (Union[JsonValue, List[NotifySinkConfig]]): The raw list, or a list of models.

        Returns:
            Union[JsonValue, List[NotifySinkConfig]]: The value, unchanged.

        Raises:
            SEOrchestratorNotifyConfigInvalidSinks: If it is not a non-empty list.

        Notes:
            - The message names only the type, since a misplaced value may be a webhook address.
        """
        if isinstance(value, list) and value:
            return value
        raise SEOrchestratorNotifyConfigInvalidSinks(
            f"Invalid orchestrator.notify.sinks: an empty or non-list value of type {type(value).__name__}.",
            "Must be a non-empty list of sinks.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def sinks_for(self, event: NotifyEvent) -> List[NotifySinkConfig]:
        """Select the sinks that accept one event.

        Args:
            event (NotifyEvent): The event to tell.

        Returns:
            List[NotifySinkConfig]: The sinks that accept the event, in the order they are written.

        Notes:
            - Models never log, so the selection is logged by the caller.
        """
        return [sink for sink in self.sinks if sink.accepts(event)]
