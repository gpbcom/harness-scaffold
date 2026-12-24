from __future__ import annotations

# Standard library imports
from abc import abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.adoption.step.option.option import AdoptOptions


class AdoptStep(AsyncRunnable):
    """Base of the steps of ``adopt``, one runnable per run.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, declared by each concrete step.
        state (AdoptState): The state the steps of the flow share.
        console (TerminalConsole): The console the step talks to the person through.
        registry (Registry): The registry of packs and adapters.
        options (AdoptOptions): The options of the command, the default ones unless the factory sets others.
        exit_code (ExitCode): The exit code, read after the run. Any value but success stops the flow.
        logger (Logger): Logger instance.

    Notes:
        - A concrete step writes ``perform`` only. ``initialize`` and ``close`` have nothing to acquire or release by
          default.
    """

    STAGE: ClassVar[AdoptStage]

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.state = state
        self.console = console
        self.registry = registry
        self.options = AdoptOptions()
        self.exit_code = ExitCode.SUCCESS
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing, as most steps need nothing."""

    async def run(self) -> None:
        """Perform the work of the step."""
        self.logger.debug("Performing the step of stage %s.", self.STAGE)
        await self.perform()

    async def close(self) -> None:
        """Release nothing, as most steps hold nothing."""

    @abstractmethod
    async def perform(self) -> None:
        """Do the work of one step."""
