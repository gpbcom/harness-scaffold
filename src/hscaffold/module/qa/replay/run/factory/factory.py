from __future__ import annotations

# Standard library imports
import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.replay.run.run import QaReplayRun
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class QaReplayRunFactory(RunnableFactory[QaReplayRun]):
    """Factory that builds the replay run of one finding.

    Attributes:
        project (Path): The folder of the project, which the script and evidence paths are relative to.
        ledger_folder (Path): The folder of the bug ledger.
        scenarios_folder (Path): The folder of the scenarios.
        runs_folder (Path): The folder of the runs, which receives the evidence.
        fingerprint (str): The fingerprint of the finding.
        build (str): The name of the build replayed against.
        runner (Optional[ScriptRunner]): What plays the script, a child process when ``None``.
        environment (bool): Whether a test-environment contract restores the environment, ignored without a runner.
        target (Optional[str]): The test environment told to the script.
        hidden (Sequence[str]): The names of the variables the script never sees.
        flaky_history (Sequence[bool]): The runs of the script, oldest first, where ``True`` means flaky.
        today (Optional[datetime.date]): The day of the replay, the current day when ``None``.
        local (bool): Whether the script may be played outside the isolated runner.
        logger (Logger): Logger instance.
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
        """Create the factory.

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
        self.environment = environment
        self.target = target
        self.hidden = hidden
        self.flaky_history = flaky_history
        self.today = today
        self.local = local
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> QaReplayRun:
        """Build a new replay run.

        Returns:
            QaReplayRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating the replay run of %s.", self.fingerprint)
        return QaReplayRun(
            self.project,
            self.ledger_folder,
            self.scenarios_folder,
            self.runs_folder,
            self.fingerprint,
            self.build,
            runner=self.runner,
            environment=self.environment,
            target=self.target,
            hidden=self.hidden,
            flaky_history=self.flaky_history,
            today=self.today,
            local=self.local,
        )
