from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.install.install import AdoptionInstall
from hscaffold.module.adoption.step.step import AdoptStep


class InstallStep(AdoptStep):
    """The step of ``adopt`` that installs the harness on the project (UC-F2-07).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs.
        state (AdoptState): The state the steps of the flow share.
        console (TerminalConsole): The console the step talks to the person through.
        registry (Registry): The registry of packs and adapters.
        options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
        exit_code (ExitCode): The exit code of the installation, read after the run.
        logger (Logger): Logger instance.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTALL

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
        """Install the harness and keep the exit code of the installation."""
        install = AdoptionInstall(self.state, self.console, self.registry, self.options, PackageVersion().read())
        self.exit_code = await install.install()
        self.logger.debug("The installation ended with %s.", self.exit_code)
