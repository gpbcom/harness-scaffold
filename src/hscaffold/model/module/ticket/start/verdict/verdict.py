from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.model.module.ticket.start.verdict.exception import (
    SEStartVerdictInvalidPlace,
    SEStartVerdictInvalidReasons,
    SEStartVerdictInvalidState,
    SEStartVerdictInvalidTicket,
    SEStartVerdictPlaceMismatch,
    SEStartVerdictReasonMissing,
)


class StartVerdict(BaseModel):
    """The verdict of the start rule for one ticket (BR-F5-08, D52, UC-F5-09).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (str): The pattern of a ticket ID.
        ticket (str): The ticket judged, as T5.11.
        state (StartState): Whether the ticket is done, in review, held or ready.
        place (StartPlace): Where a ready ticket starts.
        reasons (List[str]): Why a held ticket is held, one sentence each.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    ticket: str = Field(description="The ticket judged, as T5.11.")
    state: StartState = Field(description="Whether the ticket is done, in review, held or ready.")
    place: StartPlace = Field(default=StartPlace.CHECKOUT, description="Where a ready ticket starts.")
    reasons: List[str] = Field(default=[], description="Why a held ticket is held, one sentence each.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket ID.

        Raises:
            SEStartVerdictInvalidTicket: If the value is no ticket ID.
        """
        if not isinstance(value, str) or not re.match(cls.ID_PATTERN, value.strip()):
            raise SEStartVerdictInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket ID such as T5.11.")
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> StartState:
        """Check that ``state`` is a ``StartState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            StartState: The state.

        Raises:
            SEStartVerdictInvalidState: If the value is neither.
        """
        if isinstance(value, StartState):
            return value
        if isinstance(value, str) and value in {member.value for member in StartState}:
            return StartState(value)
        raise SEStartVerdictInvalidState(
            f"Invalid state: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in StartState) + ".",
        )

    @field_validator("place", mode="before")
    def validate_place(cls, value: Optional[JsonValue]) -> StartPlace:
        """Check that ``place`` is a ``StartPlace`` or its exact value, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            StartPlace: The place.

        Raises:
            SEStartVerdictInvalidPlace: If the value is neither.
        """
        if value is None:
            return StartPlace.CHECKOUT
        if isinstance(value, StartPlace):
            return value
        if isinstance(value, str) and value in {member.value for member in StartPlace}:
            return StartPlace(value)
        raise SEStartVerdictInvalidPlace(
            f"Invalid place: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in StartPlace) + ".",
        )

    @field_validator("reasons", mode="before")
    def validate_reasons(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``reasons`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The stripped reasons.

        Raises:
            SEStartVerdictInvalidReasons: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEStartVerdictInvalidReasons(
                f"Invalid reasons: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @model_validator(mode="after")
    def validate_state_and_place(self) -> StartVerdict:  # noqa: N804
        """Check that a held verdict has its reasons and that a worktree place goes with a ready state.

        Returns:
            StartVerdict: The model, unchanged.

        Raises:
            SEStartVerdictReasonMissing: If a held verdict has no reason.
            SEStartVerdictPlaceMismatch: If a worktree place goes with a state other than ready.
        """
        if self.state is StartState.HELD and not self.reasons:
            raise SEStartVerdictReasonMissing("Invalid reasons: empty.", "A held verdict must say what holds it.")
        if self.place is StartPlace.WORKTREE and self.state is not StartState.READY:
            raise SEStartVerdictPlaceMismatch(
                f"Invalid place: {self.place.value!r} with state {self.state.value!r}.",
                "Only a ready ticket starts in a worktree.",
            )
        return self
