from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.adoption.importer.importer import SourceImport
from hscaffold.module.adoption.step.step import AdoptStep


class ImporterStep(AdoptStep):
    """Step of ``adopt`` that imports a BMAD or OpenSpec project into the specifications.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.IMPORTER``.
        logger (Logger): Logger instance.

    Notes:
        - The step knows nothing of the registry of steps: it finds this class in its module.
        - **With no source to import it writes nothing** and keeps the exit code at success.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER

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
        """Import the source the person named, or do nothing when there is none."""
        if self.state.import_from is None:
            self.logger.debug("No source to import.")
            return
        roots = ScopeRoots(project=self.state.root, home=Path.home())
        self.exit_code = SourceImport(roots, self.state.import_from, console=self.console).import_source()
        self.logger.info("Imported the %s project, exit code %s.", self.state.import_from.value, self.exit_code)
