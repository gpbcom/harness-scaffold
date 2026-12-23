from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception import (
    SERunSnapshotIntegratedAboveTasks,
    SERunSnapshotInvalidAgents,
    SERunSnapshotInvalidElapsed,
    SERunSnapshotInvalidIntegrated,
    SERunSnapshotInvalidStopped,
    SERunSnapshotInvalidTasks,
    SERunSnapshotInvalidTicketId,
    SERunSnapshotInvalidTitle,
    SERunSnapshotInvalidWave,
    SERunSnapshotInvalidWaves,
    SERunSnapshotWaveAboveWaves,
)


class RunSnapshot(BaseModel):
    """What the journal says of one run at one moment.

    Attributes:
        ticket_id (str): The identifier of the ticket.
        title (str): The title of the ticket.
        wave (int): The wave being run, from 1.
        waves (int): The number of waves of the plan.
        elapsed_s (Optional[float]): The time since the run started, in seconds, ``None`` when not known.
        agents (List[ProgressAgentLine]): The agents of the run, in order.
        integrated (int): The tasks integrated so far.
        tasks (int): The tasks of the plan.
        stopped (bool): Whether the run of an open ticket is not live.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket_id: str = Field(description="The identifier of the ticket.")
    title: str = Field(description="The title of the ticket.")
    wave: int = Field(description="The wave being run, from 1.")
    waves: int = Field(description="The number of waves of the plan.")
    elapsed_s: Optional[float] = Field(default=None, description="The time since the run started, in seconds.")
    agents: List[ProgressAgentLine] = Field(default_factory=list, description="The agents of the run, in order.")
    integrated: int = Field(default=0, description="The tasks integrated so far.")
    tasks: int = Field(default=0, description="The tasks of the plan.")
    stopped: bool = Field(default=False, description="Whether the run of an open ticket is not live.")

    @field_validator("ticket_id", mode="before")
    def validate_ticket_id(cls, value: JsonValue) -> str:
        """Check that the ticket id is a non-empty string.

        Args:
            value (JsonValue): The raw ticket id.

        Returns:
            str: The stripped ticket id.

        Raises:
            SERunSnapshotInvalidTicketId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERunSnapshotInvalidTicketId(
                f"Invalid ticket_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SERunSnapshotInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERunSnapshotInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("wave", mode="before")
    def validate_wave(cls, value: Optional[JsonValue]) -> int:
        """Check that the wave is an integer of at least 1.

        Args:
            value (Optional[JsonValue]): The raw wave.

        Returns:
            int: The wave.

        Raises:
            SERunSnapshotInvalidWave: If the value is not such an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SERunSnapshotInvalidWave(
                f"Invalid wave: {value!r}.",
                "Must be an integer of at least 1.",
            )
        return value

    @field_validator("waves", mode="before")
    def validate_waves(cls, value: Optional[JsonValue]) -> int:
        """Check that the number of waves is an integer of at least 1.

        Args:
            value (Optional[JsonValue]): The raw number of waves.

        Returns:
            int: The number of waves.

        Raises:
            SERunSnapshotInvalidWaves: If the value is not such an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SERunSnapshotInvalidWaves(
                f"Invalid waves: {value!r}.",
                "Must be an integer of at least 1.",
            )
        return value

    @field_validator("elapsed_s", mode="before")
    def validate_elapsed_s(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that the elapsed time is ``None`` or a number of at least zero.

        Args:
            value (Optional[JsonValue]): The raw elapsed time.

        Returns:
            Optional[float]: The elapsed time, in seconds.

        Raises:
            SERunSnapshotInvalidElapsed: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise SERunSnapshotInvalidElapsed(
                f"Invalid elapsed_s: {value!r}.",
                "Must be None or a number of at least 0.",
            )
        return float(value)

    @field_validator("agents", mode="before")
    def validate_agents(cls, value: Optional[JsonValue]) -> List[ProgressAgentLine]:
        """Check that the agents are a list of lines or of dictionaries that make lines.

        Args:
            value (Optional[JsonValue]): The raw agents.

        Returns:
            List[ProgressAgentLine]: The agent lines, in the order given.

        Raises:
            SERunSnapshotInvalidAgents: If the value is not such a list or an item is refused.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERunSnapshotInvalidAgents(
                f"Invalid agents: {value!r}.",
                "Must be a list of agent lines.",
            )
        lines: List[ProgressAgentLine] = []
        for item in value:
            if isinstance(item, ProgressAgentLine):
                lines.append(item)
                continue
            try:
                lines.append(ProgressAgentLine.model_validate(item))
            except (ValidationError, SEInvalidModelException) as error:
                raise SERunSnapshotInvalidAgents(
                    f"Invalid agents: {value!r}.",
                    "Must hold only valid agent lines.",
                ) from error
        return lines

    @field_validator("integrated", mode="before")
    def validate_integrated(cls, value: Optional[JsonValue]) -> int:
        """Check that the integrated count is an integer of at least 0.

        Args:
            value (Optional[JsonValue]): The raw integrated count.

        Returns:
            int: The integrated count.

        Raises:
            SERunSnapshotInvalidIntegrated: If the value is not such an integer.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SERunSnapshotInvalidIntegrated(
                f"Invalid integrated: {value!r}.",
                "Must be an integer of at least 0.",
            )
        return value

    @field_validator("tasks", mode="before")
    def validate_tasks(cls, value: Optional[JsonValue]) -> int:
        """Check that the task count is an integer of at least 0.

        Args:
            value (Optional[JsonValue]): The raw task count.

        Returns:
            int: The task count.

        Raises:
            SERunSnapshotInvalidTasks: If the value is not such an integer.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SERunSnapshotInvalidTasks(
                f"Invalid tasks: {value!r}.",
                "Must be an integer of at least 0.",
            )
        return value

    @field_validator("stopped", mode="before")
    def validate_stopped(cls, value: Optional[JsonValue]) -> bool:
        """Check that the stopped flag is a bool.

        Args:
            value (Optional[JsonValue]): The raw flag.

        Returns:
            bool: The flag, ``False`` for ``None``.

        Raises:
            SERunSnapshotInvalidStopped: If the value is not a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SERunSnapshotInvalidStopped(f"Invalid stopped: {value!r}.", "Must be a bool.")
        return value

    @model_validator(mode="after")
    def validate_counts(self) -> RunSnapshot:  # noqa: N804
        """Check that the wave and the integrated count are not above their totals.

        Returns:
            RunSnapshot: The snapshot.

        Raises:
            SERunSnapshotWaveAboveWaves: If the wave is above the number of waves.
            SERunSnapshotIntegratedAboveTasks: If more tasks are integrated than there are.
        """
        if self.wave > self.waves:
            raise SERunSnapshotWaveAboveWaves(
                f"Invalid wave: {self.wave!r}.",
                f"Must not be above waves: {self.waves!r}.",
            )
        if self.integrated > self.tasks:
            raise SERunSnapshotIntegratedAboveTasks(
                f"Invalid integrated: {self.integrated!r}.",
                f"Must not be above tasks: {self.tasks!r}.",
            )
        return self
