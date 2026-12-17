from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig


class LimitGate:
    """Decides whether a new agent may start, given the agent, CPU and memory limits.

    Attributes:
        meter (MachineMeter): Reads the CPU and the memory of the machine.
        config (OrchestratorConfig): The limits of the run.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate only decides starts.** It holds no running agent and has no method that stops one.
        - A figure that is not known never counts as over its limit (UC-F5-10).
    """

    def __init__(
        self,
        meter: MachineMeter,
        config: Optional[OrchestratorConfig] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            meter (MachineMeter): Reads the CPU and the memory of the machine.
            config (Optional[OrchestratorConfig]): The limits; the defaults when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.meter = meter
        self.config = config if config else OrchestratorConfig()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def over_machine_limit(self) -> bool:
        """Tell whether the CPU or the memory has reached its limit.

        Returns:
            bool: ``True`` when a known figure is at or over its limit.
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
