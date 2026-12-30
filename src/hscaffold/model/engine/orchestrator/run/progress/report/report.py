from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.model.engine.orchestrator.run.progress.report.exception import (
    SEProgressReportInvalidLimits,
    SEProgressReportInvalidMachine,
    SEProgressReportInvalidNumber,
    SEProgressReportInvalidReach,
    SEProgressReportInvalidSnapshot,
)
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


class ProgressReport(BaseModel):
    """One progress report: the run, the machine and the limits at one moment.

    Attributes:
        NUMBER_MIN (int): The smallest report number.
        number (int): The number of the report, from ``NUMBER_MIN``.
        snapshot (Optional[RunSnapshot]): What the journal says of the run, ``None`` when it could not be read.
        machine (MachineReading): The reading of the machine.
        limits (OrchestratorConfig): The limits the orchestrator keeps to.
        reach (Optional[TicketReach]): The way the person reaches the ticket, ``None`` when there is none.
    """

    NUMBER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    number: int = Field(description="The number of the report, from 1.")
    snapshot: Optional[RunSnapshot] = Field(
        default=None, description="What the journal says of the run, None when it could not be read."
    )
    machine: MachineReading = Field(description="The reading of the machine.")
    limits: OrchestratorConfig = Field(
        default_factory=OrchestratorConfig, description="The limits the orchestrator keeps to."
    )
    reach: Optional[TicketReach] = Field(default=None, description="The way the person reaches the ticket.")

    @field_validator("number", mode="before")
    def validate_number(cls, value: Optional[JsonValue]) -> int:
        """Check that the number is an integer of at least ``NUMBER_MIN``.

        Args:
            value (Optional[JsonValue]): The raw number.

        Returns:
            int: The number.

        Raises:
            SEProgressReportInvalidNumber: If the value is not such an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SEProgressReportInvalidNumber(
                f"Invalid number: {value!r}.",
                f"Must be an integer of at least {cls.NUMBER_MIN}.",
            )
        return value

    @field_validator("snapshot", mode="before")
    def validate_snapshot(cls, value: Optional[JsonValue]) -> Optional[RunSnapshot]:
        """Check that the snapshot is ``None``, a snapshot or a dictionary that makes one.

        Args:
            value (Optional[JsonValue]): The raw snapshot.

        Returns:
            Optional[RunSnapshot]: The snapshot.

        Raises:
            SEProgressReportInvalidSnapshot: If the value is neither, or the dictionary is refused.
        """
        if value is None or isinstance(value, RunSnapshot):
            return value
        if not isinstance(value, dict):
            raise SEProgressReportInvalidSnapshot(
                f"Invalid snapshot: {value!r}.",
                "Must be None or a run snapshot.",
            )
        try:
            return RunSnapshot.model_validate(value)
        except (ValidationError, SEInvalidModelException) as error:
            raise SEProgressReportInvalidSnapshot(
                f"Invalid snapshot: {value!r}.",
                "Must make a valid run snapshot.",
            ) from error

    @field_validator("machine", mode="before")
    def validate_machine(cls, value: Optional[JsonValue]) -> MachineReading:
        """Check that the machine is a reading or a dictionary that makes one.

        Args:
            value (Optional[JsonValue]): The raw machine reading.

        Returns:
            MachineReading: The machine reading.

        Raises:
            SEProgressReportInvalidMachine: If the value is neither, or the dictionary is refused.
        """
        if isinstance(value, MachineReading):
            return value
        if not isinstance(value, dict):
            raise SEProgressReportInvalidMachine(
                f"Invalid machine: {value!r}.",
                "Must be a machine reading.",
            )
        try:
            return MachineReading.model_validate(value)
        except (ValidationError, SEInvalidModelException) as error:
            raise SEProgressReportInvalidMachine(
                f"Invalid machine: {value!r}.",
                "Must make a valid machine reading.",
            ) from error

    @field_validator("limits", mode="before")
    def validate_limits(cls, value: Optional[JsonValue]) -> OrchestratorConfig:
        """Check that the limits are the orchestrator configuration or a dictionary that makes it.

        Args:
            value (Optional[JsonValue]): The raw limits.

        Returns:
            OrchestratorConfig: The limits, the defaults when ``None``.

        Raises:
            SEProgressReportInvalidLimits: If the value is neither, or the dictionary is refused.
        """
        if value is None:
            return OrchestratorConfig()
        if isinstance(value, OrchestratorConfig):
            return value
        if not isinstance(value, dict):
            raise SEProgressReportInvalidLimits(
                f"Invalid limits: {value!r}.",
                "Must be an orchestrator configuration.",
            )
        try:
            return OrchestratorConfig.model_validate(value)
        except (ValidationError, SEInvalidModelException) as error:
            raise SEProgressReportInvalidLimits(
                f"Invalid limits: {value!r}.",
                "Must make a valid orchestrator configuration.",
            ) from error

    @field_validator("reach", mode="before")
    def validate_reach(cls, value: Optional[JsonValue]) -> Optional[TicketReach]:
        """Check that the reach is ``None``, a reach or a dictionary that makes one.

        Args:
            value (Optional[JsonValue]): The raw reach.

        Returns:
            Optional[TicketReach]: The reach.

        Raises:
            SEProgressReportInvalidReach: If the value is neither, or the dictionary is refused.
        """
        if value is None or isinstance(value, TicketReach):
            return value
        if not isinstance(value, dict):
            raise SEProgressReportInvalidReach(
                f"Invalid reach: {value!r}.",
                "Must be None or a ticket reach.",
            )
        try:
            return TicketReach.model_validate(value)
        except (ValidationError, SEInvalidModelException) as error:
            raise SEProgressReportInvalidReach(
                f"Invalid reach: {value!r}.",
                "Must make a valid ticket reach.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def running_agents(self) -> Optional[int]:
        """Count the agents of the snapshot that are running.

        Returns:
            Optional[int]: The number of running agents, ``None`` when there is no snapshot.
        """
        if self.snapshot is None:
            return None
        return sum(1 for agent in self.snapshot.agents if agent.state == AgentLineState.RUNNING)
