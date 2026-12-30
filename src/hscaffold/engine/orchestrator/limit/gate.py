from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading


class LimitGate:
    """Decides whether a new agent may start, given the agent, CPU, memory and volume limits.

    Attributes:
        meter (MachineMeter): Reads the CPU, the memory and the temporary folder's volume.
        config (OrchestratorConfig): The limits of the run.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate only decides starts.** It holds no running agent and has no method that stops one.
        - A figure that is not known never counts as over its limit (UC-F5-10).
        - The thresholds of the temporary folder's volume are those of ``MachineReading``, not of the configuration.
    """

    def __init__(
        self,
        meter: MachineMeter,
        config: Optional[OrchestratorConfig] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            meter (MachineMeter): Reads the CPU, the memory and the temporary folder's volume.
            config (Optional[OrchestratorConfig]): The limits; the defaults when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.meter = meter
        self.config = config if config else OrchestratorConfig()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _temp_volume_low(self, reading: MachineReading) -> bool:
        """Tell whether the volume of the run's temporary folder is nearly out of inodes or of room.

        Args:
            reading (MachineReading): The figures of the machine at this moment.

        Returns:
            bool: ``True`` when a known share of free inodes or free bytes is below its threshold.
        """
        inodes_percent = reading.temp_free_inodes_percent()
        bytes_percent = reading.temp_free_bytes_percent()
        low = False
        if inodes_percent is None:
            self.logger.debug("The free inodes of the temporary folder's volume are not known, so they hold nothing.")
        elif reading.temp_inodes_low():
            self.logger.info(
                "Free inodes of the temporary folder's volume at %.1f percent are below %s percent, so no agent starts.",  # noqa: E501
                inodes_percent,
                reading.TEMP_FREE_INODES_PERCENT_MIN,
            )
            low = True
        if bytes_percent is None:
            self.logger.debug("The free space of the temporary folder's volume is not known, so it holds nothing.")
        elif reading.temp_bytes_low():
            self.logger.info(
                "Free space of the temporary folder's volume at %.1f percent is below %s percent, so no agent starts.",
                bytes_percent,
                reading.TEMP_FREE_BYTES_PERCENT_MIN,
            )
            low = True
        return low

    ############################
    # Publicly Exposed Methods #
    ############################

    def over_machine_limit(self) -> bool:
        """Tell whether the machine has no room for a new agent.

        Returns:
            bool: ``True`` when a known CPU or memory figure is at or over its limit, or a known free share of the
                temporary folder's volume is below its threshold.
        """
        reading = self.meter.read()
        memory_percent = reading.memory_percent()
        over = False
        if reading.cpu_percent is None:
            self.logger.warning("The CPU figure is not known, so it is not counted as over its limit.")
        elif reading.cpu_percent >= self.config.max_cpu_percent:
            self.logger.info(
                "CPU at %.1f percent has reached the limit of %s percent, so no agent starts.",
                reading.cpu_percent,
                self.config.max_cpu_percent,
            )
            over = True
        if memory_percent is None:
            self.logger.warning("The memory figure is not known, so it is not counted as over its limit.")
        elif memory_percent >= self.config.max_memory_percent:
            self.logger.info(
                "Memory at %.1f percent has reached the limit of %s percent, so no agent starts.",
                memory_percent,
                self.config.max_memory_percent,
            )
            over = True
        if self._temp_volume_low(reading):
            over = True
        return over

    def startable(self, ready_tasks: int, running_agents: int) -> int:
        """Count the ready tasks that may start now.

        Args:
            ready_tasks (int): The number of tasks ready to start.
            running_agents (int): The number of agents running.

        Returns:
            int: The number of tasks to start, never negative.
        """
        if self.over_machine_limit():
            return 0
        count = max(0, min(ready_tasks, self.config.max_agents - running_agents))
        self.logger.debug("%d of %d ready tasks may start with %d agents running.", count, ready_tasks, running_agents)
        return count

    def may_start(self, running_agents: int) -> bool:
        """Tell whether one more agent may start.

        Args:
            running_agents (int): The number of agents running.

        Returns:
            bool: ``True`` when one agent may start.
        """
        return self.startable(1, running_agents) == 1
