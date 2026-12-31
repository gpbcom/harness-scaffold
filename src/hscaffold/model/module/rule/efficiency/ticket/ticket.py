from __future__ import annotations

# Standard library imports
import re
import sys
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.efficiency.ticket.exception import (
    SETicketFactsInvalidAgentTimeS,
    SETicketFactsInvalidCalls,
    SETicketFactsInvalidCost,
    SETicketFactsInvalidDone,
    SETicketFactsInvalidEvents,
    SETicketFactsInvalidPullRequestOpenS,
    SETicketFactsInvalidTicket,
    SETicketFactsInvalidTokens,
    SETicketFactsInvalidUntrustedRuns,
)


class TicketFacts(BaseModel):
    """The facts of one ticket that the efficiency report of a phase is written from.

    Attributes:
        TICKET_PATTERN (ClassVar[str]): The pattern of a ticket id.
        COST_MIN (ClassVar[float]): The lowest ``cost``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ticket id.
        done (bool): Whether the ticket is done.
        calls (int): The number of API calls.
        agent_time_s (Optional[int]): The agents' time in whole seconds, ``None`` meaning not known.
        tokens (Optional[Dict[str, Dict[str, int]]]): The tokens by agent kind then model, ``None`` meaning not known.
        events (List[str]): The event texts of the ticket's ``PROGRESS.md``.
        pull_request_open_s (Optional[int]): The seconds its pull request was open, ``None`` meaning not known.
        untrusted_runs (int): The runs that reported an untrusted text that asked for an action.
        cost (Optional[float]): The cost of the one-off calls named for the ticket, ``None`` meaning not known.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    COST_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The ticket id.")
    done: bool = Field(description="Whether the ticket is done.")
    calls: int = Field(default=0, description="The number of API calls.")
    agent_time_s: Optional[int] = Field(default=None, description="The agents' time in whole seconds.")
    tokens: Optional[Dict[str, Dict[str, int]]] = Field(
        default=None, description="The tokens by agent kind then model."
    )
    events: List[str] = Field(default_factory=list, description="The event texts of the ticket's PROGRESS.md.")
    pull_request_open_s: Optional[int] = Field(
        default=None, description="The seconds the ticket's pull request was open."
    )
    untrusted_runs: int = Field(
        default=0, description="The runs that reported an untrusted text that asked for an action."
    )
    cost: Optional[float] = Field(
        default=None, description="The cost of the one-off calls named for the ticket, None meaning not known."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket id and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SETicketFactsInvalidTicket: If the value is no ticket id.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_PATTERN[1:-1], text):
            raise SETicketFactsInvalidTicket(f"Invalid ticket: {value!r}.", "Must look like T5.12.")
        return text

    @field_validator("done", mode="before")
    def validate_done(cls, value: JsonValue) -> bool:
        """Check that ``done`` is a real boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SETicketFactsInvalidDone: If the value is no boolean.
        """
        if not isinstance(value, bool):
            raise SETicketFactsInvalidDone(f"Invalid done: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("calls", mode="before")
    def validate_calls(cls, value: JsonValue) -> int:
        """Check that ``calls`` is a non-negative integer, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of calls.

        Raises:
            SETicketFactsInvalidCalls: If the value is a boolean, no integer or negative.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SETicketFactsInvalidCalls(f"Invalid calls: {value!r}.", "Must be an integer of at least 0.")
        return value

    @field_validator("agent_time_s", mode="before")
    def validate_agent_time_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``agent_time_s`` is a non-negative integer, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds.

        Raises:
            SETicketFactsInvalidAgentTimeS: If the value is a boolean, no integer or negative.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SETicketFactsInvalidAgentTimeS(
                f"Invalid agent-time-s: {value!r}.", "Must be an integer of at least 0."
            )
        return value

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: JsonValue) -> Optional[Dict[str, Dict[str, int]]]:
        """Check that ``tokens`` maps agent kinds to models to counts, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, Dict[str, int]]]: The tokens, with stripped keys.

        Raises:
            SETicketFactsInvalidTokens: If a key is empty or a count is no integer of at least 0.
        """
        if value is None:
            return None
        message = "Must map each agent kind to each model to an integer of at least 0."
        if not isinstance(value, dict):
            raise SETicketFactsInvalidTokens(f"Invalid tokens: {value!r}.", message)
        result: Dict[str, Dict[str, int]] = {}
        for kind, models in value.items():
            if not kind.strip() or not isinstance(models, dict):
                raise SETicketFactsInvalidTokens(f"Invalid tokens: {value!r}.", message)
            counts: Dict[str, int] = {}
            for model, count in models.items():
                if not model.strip() or isinstance(count, bool) or not isinstance(count, int) or count < 0:
                    raise SETicketFactsInvalidTokens(f"Invalid tokens: {value!r}.", message)
                counts[model.strip()] = count
            result[kind.strip()] = counts
        return result

    @field_validator("events", mode="before")
    def validate_events(cls, value: JsonValue) -> List[str]:
        """Check that ``events`` is a list of non-empty strings, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The events.

        Raises:
            SETicketFactsInvalidEvents: If the value is no list or an event is not a non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SETicketFactsInvalidEvents(f"Invalid events: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item) for item in value]

    @field_validator("pull_request_open_s", mode="before")
    def validate_pull_request_open_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``pull_request_open_s`` is a non-negative integer, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds.

        Raises:
            SETicketFactsInvalidPullRequestOpenS: If the value is a boolean, no integer or negative.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SETicketFactsInvalidPullRequestOpenS(
                f"Invalid pull-request-open-s: {value!r}.", "Must be an integer of at least 0."
            )
        return value

    @field_validator("untrusted_runs", mode="before")
    def validate_untrusted_runs(cls, value: JsonValue) -> int:
        """Check that ``untrusted_runs`` is a non-negative integer, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of runs.

        Raises:
            SETicketFactsInvalidUntrustedRuns: If the value is a boolean, no integer or negative.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SETicketFactsInvalidUntrustedRuns(
                f"Invalid untrusted-runs: {value!r}.", "Must be an integer of at least 0."
            )
        return value

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: JsonValue) -> Optional[float]:
        """Check that ``cost`` is a finite number of at least ``COST_MIN``, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The cost.

        Raises:
            SETicketFactsInvalidCost: If the value is a boolean, no number, not finite or below ``COST_MIN``.
        """
        if value is None:
            return None
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.COST_MIN <= value <= sys.float_info.max
        ):
            raise SETicketFactsInvalidCost(f"Invalid cost: {value!r}.", "Must be a number of at least 0.")
        return float(value)
