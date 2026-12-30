from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.ticket.exception import (
    SETicketsConfigInvalidMaxRunning,
    SETicketsConfigInvalidPilots,
)


class TicketsConfig(HarnessSection):
    """The ``tickets`` section of harness.yaml, which says how the tickets of a group are started.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``tickets``.
        MAX_RUNNING_MIN (ClassVar[int]): The least value of ``max_running``.
        max_running (Optional[int]): The team's cap on tickets at once, under the key ``max-running``; ``None``
            means no cap.
        pilots (bool): Whether a group that opens a phase starts one pilot ticket of each new kind first.
    """

    SECTION: ClassVar[str] = "tickets"
    MAX_RUNNING_MIN: ClassVar[int] = 1

    max_running: Optional[int] = Field(default=None, description="The most tickets at once, no cap if absent.")
    pilots: bool = Field(default=True, description="Whether pilot tickets of each new kind start first.")

    @field_validator("max_running", mode="before")
    def validate_max_running(cls, value: JsonValue) -> Optional[int]:
        """Check that the cap is an integer within its bound, and keep ``None``.

        Args:
            value (JsonValue): The raw cap.

        Returns:
            Optional[int]: The integer, or ``None`` for no cap.

        Raises:
            SETicketsConfigInvalidMaxRunning: If the value is not an integer within its bound.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.MAX_RUNNING_MIN:
            return value
        raise SETicketsConfigInvalidMaxRunning(
            f"Invalid max-running: {value!r}.",
            f"Give a whole number of at least {cls.MAX_RUNNING_MIN}, or leave the key out for no cap.",
        )

    @field_validator("pilots", mode="before")
    def validate_pilots(cls, value: JsonValue) -> bool:
        """Check that the pilot switch is true or false, and give ``None`` the default.

        Args:
            value (JsonValue): The raw switch.

        Returns:
            bool: The boolean, ``True`` for ``None``.

        Raises:
            SETicketsConfigInvalidPilots: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SETicketsConfigInvalidPilots(f"Invalid pilots: {value!r}.", "Must be true or false.")

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Write the section, leaving out the cap while there is none.

        Args:
            handler (Callable): Pydantic's own serialisation.

        Returns:
            Dict[str, JsonValue]: The keys of the section.
        """
        written: Dict[str, JsonValue] = handler(self)
        if self.max_running is None:
            written.pop("max-running", None)
        return written
