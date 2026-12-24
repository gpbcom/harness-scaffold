from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig


class BoardLimitGate(LimitGate):
    """The limit gate of one run of the board, which reads the machine once (NFR-PERF-06).

    Attributes:
        over (Optional[bool]): Whether the machine is over its limits, ``None`` until first read.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        config: Optional[OrchestratorConfig] = None,
        meter: Optional[MachineMeter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            config (Optional[OrchestratorConfig]): The limits, the defaults when ``None``.
            meter (Optional[MachineMeter]): The reader of the machine, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(meter if meter else MachineMeter(), config)
        self.over: Optional[bool] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def over_machine_limit(self) -> bool:
        """Tell whether the machine is over its limits, reading it the first time only.

        Returns:
            bool: ``True`` when a known figure is at or over its limit.
        """
        if self.over is None:
            self.over = super().over_machine_limit()
            self.logger.debug("The machine is over its limits: %s.", self.over)
        return self.over
