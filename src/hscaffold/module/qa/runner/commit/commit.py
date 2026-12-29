from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.commit.environment.environment import BuildEnvironment
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.runner.commit.fingerprint.fingerprint import RunFingerprints
from hscaffold.module.qa.runner.commit.rule.rule import CommitVerdictRule
from hscaffold.module.qa.runner.environment.environment import BuildEnvironmentProcess
from hscaffold.module.qa.runner.environment.factory.factory import BuildEnvironmentFactory
from hscaffold.module.qa.runner.exception import SEQaRunnerEnvironmentFailed, SEQaRunnerError
from hscaffold.module.qa.runner.export.export import SpecExport
from hscaffold.module.qa.runner.run.factory.factory import IsolatedRunFactory
from hscaffold.module.qa.runner.run.ledger.ledger import RunLedger
from hscaffold.module.qa.runner.run.run import IsolatedRun
from hscaffold.module.qa.scenario.commit.commit import CommitScenarios
from hscaffold.module.qa.scenario.commit.item.item import TicketItems
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from hscaffold.module.qa.verdict.store.store import VerdictStore


class CommitRun(AsyncRunnable):
    """One run of the QA fleet on the build of one commit (UC-F6-09, step 7).

    Attributes:
        RELEASE_PREFIX (ClassVar[str]): The start of the release name of a commit run.
        COMMIT_DIGITS (ClassVar[int]): How many characters of the commit the release name keeps.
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
        environment (Optional[BuildEnvironmentProcess]): The test environment, ``None`` until built.
        isolated (Optional[IsolatedRun]): The isolated run of the fleet, ``None`` until built.
        selected (List[QaScenario]): The scenarios the run plays.
        run_id (Optional[str]): The ID of the isolated run, ``None`` until it ends.
        verdict (Optional[CommitVerdict]): The verdict of BR-F6-09, ``None`` until decided.
        logger (Logger): The logger of the run.

    Notes:
        - **The fleet runs only through the isolated runner, and no control of it is skipped (BR-F8-04).**
        - A run that did not complete gives no verdict file to read, so it does not pass.
        - It starts no persona agent.
    """

    RELEASE_PREFIX: ClassVar[str] = "commit-"
    COMMIT_DIGITS: ClassVar[int] = 12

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
        """Create the run.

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
        self.environment: Optional[BuildEnvironmentProcess] = None
        self.isolated: Optional[IsolatedRun] = None
        self.selected: List[QaScenario] = []
        self.run_id: Optional[str] = None
        self.verdict: Optional[CommitVerdict] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _isolated_run(self, built: BuildEnvironment) -> IsolatedRun:
        """Select the scenarios and build the isolated run of the test environment.

        Args:
            built (BuildEnvironment): The test environment of the commit.

        Returns:
            IsolatedRun: The run, not yet initialised.
        """
        spec_ids = TicketItems().read(self.ticket)
        self.selected = CommitScenarios(ScenarioStore(self.scenarios)).select(self.delivered, self.current, spec_ids)
        run_input = RunInput(
            release=self.RELEASE_PREFIX + self.commit[: self.COMMIT_DIGITS],
            build=built.build,
            spec_checksum=SpecExport(self.settings.code_extensions).checksum(self.specs),
            fleet_version=self.fleet_version,
            seed=self.seed,
        )
        self.logger.debug("The release of the commit run is %s.", run_input.release)
        return IsolatedRunFactory(
            run_input,
            self.specs,
            self.code,
            self.runs,
            target=built.address,
            settings=self.settings,
            runtime=self.runtime,
            contract=built.contract,
            command=[*self.command, *[scenario.id for scenario in self.selected]],
            allowlist=self.allowlist,
        ).create()

    def _run_verdict(self, isolated: IsolatedRun) -> Optional[RunVerdict]:
        """Read the verdict of a finished isolated run, or of the stored run it duplicates.

        Args:
            isolated (IsolatedRun): The finished run.

        Returns:
            Optional[RunVerdict]: The verdict, or ``None`` when the run did not complete or wrote none.
        """
        record = isolated.record
        if record is None or record.status != RunStatus.COMPLETED:
            self.logger.warning("The run of the commit %s did not complete.", self.commit)
            return None
        folder = isolated.folder or RunLedger(self.runs).folder(record)
        run_verdict = VerdictStore().read(folder / IsolatedRun.OUTPUT_FOLDER)
        if run_verdict is None:
            self.logger.warning("The run %s has no verdict.", record.run_id)
        return run_verdict

    ############################
    # Publicly Exposed Methods #
    ############################

    def set_up(self) -> bool:
        """Tell whether the QA fleet is set up for the project.

        Returns:
            bool: True when the ``qa`` module is on and ``qa.build-environment`` is given.
        """
        return self.config.modules.qa and self.config.qa is not None and self.config.qa.build_environment is not None

    async def initialize(self) -> None:
        """Start the test environment of the commit, or decide the verdict when it cannot be started."""
        qa = self.config.qa
        if not self.set_up() or qa is None or qa.build_environment is None:
            self.verdict = CommitVerdictRule().not_set_up(self.commit)
            self.logger.warning("The QA fleet is not set up, and it is needed to run the commit %s.", self.commit)
            return
        self.environment = BuildEnvironmentFactory(
            qa.build_environment, self.commit, self.project, self.start_timeout_s
        ).create()
        try:
            await self.environment.initialize()
        except SEQaRunnerEnvironmentFailed:
            self.verdict = CommitVerdictRule().judge(self.commit, None, [], None)
            self.logger.warning("The test environment of the commit %s failed.", self.commit)
            return
        self.logger.info("Initialised the commit run of %s.", self.commit)

    async def run(self) -> None:
        """Play the scenarios against the test environment and give the verdict."""
        if self.verdict is not None or self.environment is None or self.environment.environment is None:
            self.logger.debug("Nothing to run.")
            return
        built = self.environment.environment
        try:
            isolated = self._isolated_run(built)
            self.isolated = isolated
            await isolated.execute()
        except SEQaRunnerError as error:
            self.logger.warning("The isolated run of %s failed: %s.", self.commit, type(error).__name__)
            self.verdict = CommitVerdictRule().judge(self.commit, None, [], None, build=built.build)
            return
        run_id = isolated.record.run_id if isolated.record is not None else None
        self.run_id = run_id
        reader = RunFingerprints(BugLedger(self.ledger))
        fingerprints = reader.of_run(run_id) if run_id is not None else []
        baseline = None if self.baseline_run is None else reader.of_run(self.baseline_run)
        self.verdict = CommitVerdictRule().judge(
            self.commit, self._run_verdict(isolated), fingerprints, baseline, build=built.build
        )
        self.logger.info("Ran the fleet on the commit %s: %s.", self.commit, self.verdict.reason.value)

    async def close(self) -> None:
        """Stop the test environment, safely at any point."""
        if self.environment is not None:
            await self.environment.close()
        self.logger.debug("Closed the commit run.")
