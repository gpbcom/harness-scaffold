from __future__ import annotations

# Standard library imports
import re
import sys
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.rule.efficiency.ticket.exception import (
    SETicketFactsInvalidAgentTimeS,
    SETicketFactsInvalidApprovalToStart,
    SETicketFactsInvalidCalls,
    SETicketFactsInvalidCost,
    SETicketFactsInvalidDone,
    SETicketFactsInvalidEvents,
    SETicketFactsInvalidHeldReasons,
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
        APPROVAL_TO_START_S_MIN (ClassVar[int]): The lowest ``approval_to_start_s``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ticket id.
        done (bool): Whether the ticket is done.
        calls (int): The number of API calls.
        agent_time_s (Optional[int]): The agents' time in whole seconds, ``None`` meaning not known.
        tokens (Optional[List[CountGroup]]): The tokens of each agent kind by model, ``None`` meaning not known.
        events (List[str]): The event texts of the ticket's ``PROGRESS.md``.
        pull_request_open_s (Optional[int]): The seconds its pull request was open, ``None`` meaning not known.
        untrusted_runs (int): The runs that reported an untrusted text that asked for an action.
        cost (Optional[float]): The cost of the one-off calls named for the ticket, ``None`` meaning not known.
        approval_to_start_s (Optional[int]): The seconds from the plan's approval to the first build run,
            ``None`` meaning not known.
        held_reasons (List[str]): The reasons the start rule gave for holding the ticket meanwhile.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    COST_MIN: ClassVar[float] = 0.0
    APPROVAL_TO_START_S_MIN: ClassVar[int] = 0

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
    tokens: Optional[List[CountGroup]] = Field(default=None, description="The tokens by agent kind then model.")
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
    approval_to_start_s: Optional[int] = Field(
        default=None, description="The seconds from the plan's approval to the first build run."
    )
    held_reasons: List[str] = Field(
        default_factory=list, description="The reasons the start rule gave for holding the ticket."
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
    def validate_tokens(cls, value: Union[JsonValue, List[CountGroup]]) -> Optional[List[CountGroup]]:
        """Read ``tokens`` from a mapping of agent kind to model counts or from a list, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, List[CountGroup]]): The raw input.

        Returns:
            Optional[List[CountGroup]]: The tokens of each agent kind, with stripped keys.

        Raises:
            SETicketFactsInvalidTokens: If a key is empty or given twice, or a count is no integer of at least 0.
        """
        if value is None:
            return None
        refusal = SETicketFactsInvalidTokens(
            f"Invalid tokens: {value!r}.", "Must map each agent kind to each model to an integer of at least 0."
        )
        items: List[Union[JsonValue, CountGroup]] = []
        if isinstance(value, dict):
            if any(not isinstance(models, dict) for models in value.values()):
                raise refusal
            items.extend({"key": kind, "counts": models} for kind, models in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        groups: Dict[str, CountGroup] = {}
        for item in items:
            try:
                group = CountGroup.model_validate(item)
                kind = group.key.strip()
                counts = [CountEntry(key=entry.key.strip(), count=entry.count) for entry in group.counts]
                rebuilt = CountGroup(key=kind, counts=counts)
            except (SEInvalidModelException, ValidationError) as error:
                raise refusal from error
            if kind in groups:
                raise refusal
            groups[kind] = rebuilt
        return list(groups.values())

    @field_serializer("tokens")
    def serialize_tokens(self, tokens: Optional[List[CountGroup]]) -> Optional[Dict[str, Dict[str, int]]]:
        """Write ``tokens`` back as the mapping of agent kind to model counts.

        Args:
            tokens (Optional[List[CountGroup]]): The tokens of each agent kind.

        Returns:
            Optional[Dict[str, Dict[str, int]]]: The counts by agent kind then model, or ``None``.
        """
        if tokens is None:
            return None
        return {group.key: {entry.key: entry.count for entry in group.counts} for group in tokens}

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

    @field_validator("approval_to_start_s", mode="before")
    def validate_approval_to_start_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``approval_to_start_s`` is an integer of at least its bound, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds.

        Raises:
            SETicketFactsInvalidApprovalToStart: If the value is a boolean, no integer or below
                ``APPROVAL_TO_START_S_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.APPROVAL_TO_START_S_MIN:
            raise SETicketFactsInvalidApprovalToStart(
                f"Invalid approval-to-start-s: {value!r}.", "Must be an integer of at least 0."
            )
        return value

    @field_validator("held_reasons", mode="before")
    def validate_held_reasons(cls, value: JsonValue) -> List[str]:
        """Check that ``held_reasons`` is a list of non-empty strings and strip them, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped reasons.

        Raises:
            SETicketFactsInvalidHeldReasons: If the value is no list or a reason is not a non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SETicketFactsInvalidHeldReasons(
                f"Invalid held-reasons: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]
