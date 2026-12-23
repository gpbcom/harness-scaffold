from __future__ import annotations

# Standard library imports
import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.replay import BugReplay
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.replay.exception import SEReplayArgumentInvalid, SEReplayEnvironmentAborted
from hscaffold.module.qa.replay.finding.finding import ReplayFinding
from hscaffold.module.qa.replay.script.runner.runner import ProcessScriptRunner
from hscaffold.module.qa.replay.text.text import ReplayText
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.quarantine.quarantine import ScriptQuarantine
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class QaReplayRun(AsyncRunnable):
    """Replays one finding of the ledger by playing its stored script once (UC-F8-06).

    Attributes:
        project (Path): The folder of the project, which the script and evidence paths are relative to.
        ledger_folder (Path): The folder of the bug ledger.
        scenarios_folder (Path): The folder of the scenarios.
        runs_folder (Path): The folder of the runs, which receives the evidence.
        fingerprint (str): The fingerprint of the finding.
        build (str): The name of the build replayed against.
        runner (Optional[ScriptRunner]): What plays the script, built by ``initialize`` when none is given.
        environment (bool): Whether a test-environment contract restores the environment, false without a runner.
        target (Optional[str]): The test environment told to the script, when the runner is built here.
        hidden (Sequence[str]): The names of the variables the script never sees, when the runner is built here.
        flaky_history (Sequence[bool]): The runs of the script, oldest first, where ``True`` means flaky.
        today (Optional[datetime.date]): The day of the replay, the current day when ``None``.
        local (bool): Whether the script may be played on this machine, outside the isolated runner.
        report (Optional[BugReport]): The finding, once initialised.
        scenario (Optional[QaScenario]): The scenario of the finding, once initialised.
        replay (Optional[BugReplay]): The dated replay, once run.
        quarantined (bool): Whether the script is quarantined, once initialised.
        recorded (bool): Whether the replay was recorded on the finding.
        lines (List[str]): The result lines, once run.
        folder (Optional[Path]): The evidence folder, once initialised.
        logger (Logger): Logger instance.

    Notes:
        - **It starts no agent** (BR-F8-04): the script alone decides the outcome (BR-F8-02).
        - **Without a given runner, the script is played on this machine, outside the isolated runner, and only when
          ``local`` allows it** (the exception of BR-F8-04). Otherwise the replay is refused before anything runs.
        - **Never logs a finding's text**, only the fingerprint and counts.
    """

    def __init__(
        self,
        project: Path,
        ledger_folder: Path,
        scenarios_folder: Path,
        runs_folder: Path,
        fingerprint: str,
        build: str,
        runner: Optional[ScriptRunner] = None,
        environment: bool = False,
        target: Optional[str] = None,
        hidden: Sequence[str] = (),
        flaky_history: Sequence[bool] = (),
        today: Optional[datetime.date] = None,
        local: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            project (Path): The folder of the project.
            ledger_folder (Path): The folder of the bug ledger.
            scenarios_folder (Path): The folder of the scenarios.
            runs_folder (Path): The folder of the runs.
            fingerprint (str): The fingerprint of the finding.
            build (str): The name of the build replayed against.
            runner (Optional[ScriptRunner]): What plays the script, a child process by default.
            environment (bool): Whether to restore the environment first, ignored without a runner.
            target (Optional[str]): The test environment, not told to the script by default.
            hidden (Sequence[str]): The names of the variables removed from the environment of the script.
            flaky_history (Sequence[bool]): The runs of the script, oldest first, where ``True`` means flaky.
            today (Optional[datetime.date]): The day of the replay, the current day by default.
            local (bool): Whether to allow the script to be played outside the isolated runner, refused by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.project = project
        self.ledger_folder = ledger_folder
        self.scenarios_folder = scenarios_folder
        self.runs_folder = runs_folder
        self.fingerprint = fingerprint
        self.build = build
        self.runner = runner
        self.environment = environment and runner is not None
        self.target = target
        self.hidden = hidden
        self.flaky_history = flaky_history
        self.today = today
        self.local = local
        self.report: Optional[BugReport] = None
        self.scenario: Optional[QaScenario] = None
        self.replay: Optional[BugReplay] = None
        self.quarantined = False
        self.recorded = False
        self.lines: List[str] = []
        self.folder: Optional[Path] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _evidence(self, folder: Path, attempt: ScriptAttempt) -> List[str]:
        """Give the evidence paths relative to the project, sorted.

        Args:
            folder (Path): The evidence folder.
            attempt (ScriptAttempt): What the play gave, its paths relative to the evidence folder.

        Returns:
            List[str]: The paths with ``/``, as given when the folder is not below the project.
        """
        paths = list(attempt.evidence)
        if folder.is_relative_to(self.project):
            paths = [(folder / path).relative_to(self.project).as_posix() for path in paths]
        self.logger.debug("The replay of %s has %d pieces of evidence.", self.fingerprint, len(paths))
        return sorted(paths)

    def _record(self, report: BugReport, replay: BugReplay) -> None:
        """Add the replay to the finding in the ledger.

        Args:
            report (BugReport): The finding.
            replay (BugReplay): The replay to add.

        Raises:
            SEBugLedgerUnwritable: If the ledger file cannot be written.
        """
        updated = BugReport.model_validate({**report.model_dump(by_alias=True), "replays": [*report.replays, replay]})
        BugLedger(self.ledger_folder).write(updated)
        self.recorded = True
        self.logger.info("Recorded replay %d of %s.", len(updated.replays), self.fingerprint)

    def _host_runner(self, script: Path, scenario: QaScenario, folder: Path) -> ScriptRunner:
        """Give what plays the script on this machine, when the replay is allowed outside the isolated runner.

        Args:
            script (Path): The Python file of the scenario.
            scenario (QaScenario): The scenario played.
            folder (Path): The evidence folder.

        Returns:
            ScriptRunner: A runner that plays the script in a child process.

        Raises:
            SEReplayArgumentInvalid: If ``local`` does not allow it.
        """
        if not self.local:
            self.logger.error("The replay of %s is refused: it cannot run isolated.", self.fingerprint)
            raise SEReplayArgumentInvalid(
                "A replay cannot run in the isolated runner yet, so the script was not played.",
                "Read the script, then pass --local to play it on this machine, outside the isolated runner.",
            )
        self.logger.warning("The replay of %s runs outside the isolated runner.", self.fingerprint)
        return ProcessScriptRunner(script, scenario, folder, self.target, self.hidden)

    async def _restore(self, runner: ScriptRunner) -> None:
        """Restore the test environment when a contract is given.

        Args:
            runner (ScriptRunner): What restores the environment.

        Raises:
            SEReplayEnvironmentAborted: If the environment cannot be restored.
        """
        if not self.environment:
            self.logger.warning("Nothing is restored: the replay of %s is degraded.", self.fingerprint)
            return
        try:
            await runner.restore()
        except SEVerdictRestoreFailed as error:
            self.logger.error("The replay of %s is aborted: %s.", self.fingerprint, type(error).__name__)
            raise SEReplayEnvironmentAborted(
                f"The replay of {self.fingerprint} ended with aborted-env, the environment cannot be restored.",
                "Check the test environment, then run the command again.",
            ) from error
        self.logger.info("Restored the environment before the replay of %s.", self.fingerprint)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Read the finding, check its script and scenario, and prepare the runner.

        Raises:
            SEReplayArgumentInvalid: If no runner is given and ``local`` does not allow a play on this machine.
            SEReplayFingerprintUnknown: If the ledger holds no file for the fingerprint.
            SEReplayScriptMissing: If the script of the finding is missing.
            SEReplayScenarioMissing: If the scenario of the finding is missing or refused.
            SEBugLedgerUnreadable: If the ledger file cannot be read or is refused.
        """
        finding = ReplayFinding(self.project, BugLedger(self.ledger_folder), self.scenarios_folder)
        self.report = finding.report(self.fingerprint)
        script = finding.script(self.report)
        self.scenario = finding.scenario(self.report)
        self.quarantined = ScriptQuarantine().quarantined(self.flaky_history)
        self.folder = self.runs_folder / f"replay-{self.fingerprint}-{len(self.report.replays) + 1}"
        if self.runner is None:
            self.runner = self._host_runner(script, self.scenario, self.folder)
        self.logger.debug("Initialised the replay of %s.", self.fingerprint)

    async def run(self) -> None:
        """Restore, play the script once, describe the replay and record it unless the script is quarantined.

        Raises:
            SEReplayEnvironmentAborted: If the environment cannot be restored.
            SEReplayScriptUnreadable: If the script gives no valid attempt.
            SEBugLedgerUnwritable: If the ledger file cannot be written.
        """
        assert self.report is not None
        assert self.scenario is not None
        assert self.runner is not None
        assert self.folder is not None
        await self._restore(self.runner)
        attempt = await self.runner.play(self.scenario.id)
        self.replay = BugReplay(
            date=self.today or datetime.date.today(),
            build=self.build,
            outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED,
            degraded=not self.environment,
            failed_then=attempt.failed_then,
            evidence=self._evidence(self.folder, attempt),
        )
        self.lines = ReplayText().lines(self.report, self.scenario, self.replay, self.quarantined)
        self.logger.info("Replayed %s: %s.", self.fingerprint, self.replay.outcome.value)
        if self.quarantined:
            self.logger.warning("The replay of %s is not recorded: its script is quarantined.", self.fingerprint)
            return
        self._record(self.report, self.replay)

    async def close(self) -> None:
        """Release nothing, as the run holds no resource, and stay safe after a failed ``initialize``."""
        self.logger.debug("Closed the replay run of %s.", self.fingerprint)
