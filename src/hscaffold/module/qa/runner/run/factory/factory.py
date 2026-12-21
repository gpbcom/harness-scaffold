from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.run.run import IsolatedRun


class IsolatedRunFactory(RunnableFactory[IsolatedRun]):
    """Build the isolated run of the fleet.

    Attributes:
        run_input (RunInput): The inputs of the run.
        specs (Path): The specification folder.
        code (Path): The code folder.
        runs (Path): The runs folder.
        target (str): The public address of the product.
        settings (RunnerSettings): The settings of the runner.
        runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
        contract (Optional[str]): The URL of the test-environment contract, or ``None`` for a degraded run.
        command (Sequence[str]): The command run in the container.
        allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
        force (bool): True to run a completed run again.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        run_input: RunInput,
        specs: Path,
        code: Path,
        runs: Path,
        target: str,
        settings: RunnerSettings,
        runtime: Optional[Sequence[str]] = None,
        contract: Optional[str] = None,
        command: Sequence[str] = (),
        allowlist: Optional[Path] = None,
        force: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            run_input (RunInput): The inputs of the run.
            specs (Path): The specification folder.
            code (Path): The code folder.
            runs (Path): The runs folder.
            target (str): The public address of the product.
            settings (RunnerSettings): The settings of the runner.
            runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
            contract (Optional[str]): The URL of the test-environment contract, or ``None``.
            command (Sequence[str]): The command run in the container.
            allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
            force (bool): True to run a completed run again.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.run_input = run_input
        self.specs = specs
        self.code = code
        self.runs = runs
        self.target = target
        self.settings = settings
        self.runtime = runtime
        self.contract = contract
        self.command = command
        self.allowlist = allowlist
        self.force = force
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> IsolatedRun:
        """Build a new isolated run.

        Returns:
            IsolatedRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating an isolated run of %s.", self.target)
        return IsolatedRun(
            self.run_input,
            self.specs,
            self.code,
            self.runs,
            self.target,
            self.settings,
            self.runtime,
            self.contract,
            self.command,
            self.allowlist,
            self.force,
        )
