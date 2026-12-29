from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.commit.commit import CommitRun


class CommitRunFactory(RunnableFactory[CommitRun]):
    """Build the run of the QA fleet on the build of one commit.

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        commit (str): The commit under test, in lower-case hexadecimal.
        project (Path): The working folder of the ``build-environment`` command.
        specs (Path): The specification folder.
        code (Path): The code folder.
        runs (Path): The runs folder.
        scenarios (Path): The root of the scenario store.
        ledger (Path): The folder of the bug ledger.
        ticket (Path): The ticket's ``TICKET.md``.
        delivered (Sequence[str]): The delivered releases, whose scenarios are the regression scripts.
        settings (RunnerSettings): The settings of the runner.
        fleet_version (str): The version of the fleet.
        seed (str): The seed of the run.
        command (Sequence[str]): The command run in the container, before the scenario IDs.
        current (Optional[str]): The release being built, ``None`` for none.
        baseline_run (Optional[str]): The run on the head before the fix, ``None`` for none.
        runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
        allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
        start_timeout_s (Optional[float]): The time limit of the build environment, ``None`` for default.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        config: HarnessConfig,
        commit: str,
        project: Path,
        specs: Path,
        code: Path,
        runs: Path,
        scenarios: Path,
        ledger: Path,
        ticket: Path,
        delivered: Sequence[str],
        settings: RunnerSettings,
        fleet_version: str,
        seed: str,
        command: Sequence[str],
        current: Optional[str] = None,
        baseline_run: Optional[str] = None,
        runtime: Optional[Sequence[str]] = None,
        allowlist: Optional[Path] = None,
        start_timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            commit (str): The commit under test, in lower-case hexadecimal.
            project (Path): The working folder of the ``build-environment`` command.
            specs (Path): The specification folder.
            code (Path): The code folder.
            runs (Path): The runs folder.
            scenarios (Path): The root of the scenario store.
            ledger (Path): The folder of the bug ledger.
            ticket (Path): The ticket's ``TICKET.md``.
            delivered (Sequence[str]): The delivered releases, whose scenarios are the regression scripts.
            settings (RunnerSettings): The settings of the runner.
            fleet_version (str): The version of the fleet.
            seed (str): The seed of the run.
            command (Sequence[str]): The command run in the container, before the scenario IDs.
            current (Optional[str]): The release being built, ``None`` for none.
            baseline_run (Optional[str]): The run on the head before the fix, ``None`` for none.
            runtime (Optional[Sequence[str]]): The runtime command prefix, or ``None`` to find one.
            allowlist (Optional[Path]): The allowlist file, or ``None`` for the shipped one.
            start_timeout_s (Optional[float]): The time limit of the build environment, ``None`` for default.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.config = config
        self.commit = commit
        self.project = project
        self.specs = specs
        self.code = code
        self.runs = runs
        self.scenarios = scenarios
        self.ledger = ledger
        self.ticket = ticket
        self.delivered = delivered
        self.settings = settings
        self.fleet_version = fleet_version
        self.seed = seed
        self.command = command
        self.current = current
        self.baseline_run = baseline_run
        self.runtime = runtime
        self.allowlist = allowlist
        self.start_timeout_s = start_timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> CommitRun:
        """Build a new commit run.

        Returns:
            CommitRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating a commit run of %s.", self.commit)
        return CommitRun(
            self.config,
            self.commit,
            self.project,
            self.specs,
            self.code,
            self.runs,
            self.scenarios,
            self.ledger,
            self.ticket,
            self.delivered,
            self.settings,
            self.fleet_version,
            self.seed,
            self.command,
            self.current,
            self.baseline_run,
            self.runtime,
            self.allowlist,
            self.start_timeout_s,
        )
