from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionNothingFoundError
from hscaffold.module.adoption.scan.scan import ProjectScan
from hscaffold.module.adoption.scan.view.view import ScanView
from hscaffold.module.adoption.step.step import AdoptStep


class ScanStep(AdoptStep):
    """First step of ``adopt``: scan the existing project and show what was found.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.SCAN``.
        logger (Logger): Logger instance.

    Notes:
        - The scan knows nothing of the registry of steps: ``AdoptStepRegistry`` finds this class in its module.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.SCAN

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
        super().__init__(state, console, registry)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Scan the project, keep the result in the state and display it.

        Raises:
            SEAdoptionNothingFoundError: When the scan finds nothing to adopt.
        """
        result = await ProjectScan(self.state.root, self.registry).scan()
        if result.is_empty():
            self.logger.error("Nothing found in %s.", self.state.root.as_posix())
            raise SEAdoptionNothingFoundError(
                f"Nothing found in {self.state.root.as_posix()}.",
                'Run "hscaffold init" to set up a new project.',
            )
        self.state.scan = result
        ScanView(self.console).display(result)
        self.logger.info("Scanned %s.", self.state.root.as_posix())
