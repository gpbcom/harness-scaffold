from __future__ import annotations

# Standard library imports
import asyncio
import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.module.qa.replay.exception import SEReplayArgumentInvalid
from hscaffold.module.qa.replay.item.item import ReplayItem
from hscaffold.module.qa.replay.run.factory.factory import QaReplayRunFactory
from hscaffold.module.qa.replay.text.text import ReplayText
from hscaffold.module.qa.runner.settings.settings import RunnerSettingsSection
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class QaReplay:
    """Replay one reported bug, named by its fingerprint or by its filed item, and print the result (UC-F8-06).

    Attributes:
        LEDGER_FOLDER (ClassVar[str]): The folder of the bug ledger, relative to the project.
        SCENARIOS_FOLDER (ClassVar[str]): The folder of the scenarios, relative to the project.
        RUNS_FOLDER (ClassVar[str]): The folder of the runs, relative to the project.
        CONFIG_FILE (ClassVar[str]): The configuration file of the project.
        BUILD (ClassVar[str]): The name of the build when none is given.
        project (Path): The folder of the project.
        fingerprint (Optional[str]): The fingerprint of the finding, ``None`` when an item is given.
        item (Optional[str]): The identifier of the filed item, ``None`` when a fingerprint is given.
        target (Optional[str]): The test environment told to the script.
        build (Optional[str]): The name of the build replayed against.
        adapter (Optional[ProjectToolAdapter]): The project-management adapter, the configured one when ``None``.
        runner (Optional[ScriptRunner]): What plays the script, a child process when ``None``.
        environment (bool): Whether a test-environment contract restores the environment.
        flaky_history (Sequence[bool]): The runs of the script, oldest first, where ``True`` means flaky.
        console (TerminalConsole): The console the result lines are printed through.
        today (Optional[datetime.date]): The day of the replay, the current day when ``None``.
        local (bool): Whether the script may be played on this machine, outside the isolated runner.
        logger (Logger): The logger of the replay.

    Notes:
        - **The standard output and the exit code are the interface** (I-T01-01).
        - **The project tool is only read**, through its adapter (BR-F8-05).
        - The script alone decides the outcome (BR-F8-02), and no agent is started (BR-F8-04).
        - **No replay runs in the isolated runner yet**: without a given runner it is refused, unless ``local`` allows
          the exception of BR-F8-04, which prints a warning line before the script runs.
        - The folders stand for the Proposed ``qa.ledger-dir``, ``qa.scenarios-dir`` and ``qa.runs-dir`` settings,
          as ``qa/personas`` does for the personas.
    """

    LEDGER_FOLDER: ClassVar[str] = "qa/ledger"
    SCENARIOS_FOLDER: ClassVar[str] = "qa/scenarios"
    RUNS_FOLDER: ClassVar[str] = "qa/runs"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    BUILD: ClassVar[str] = "unknown"

    def __init__(
        self,
        project: Path,
        fingerprint: Optional[str] = None,
        item: Optional[str] = None,
        target: Optional[str] = None,
        build: Optional[str] = None,
        adapter: Optional[ProjectToolAdapter] = None,
        runner: Optional[ScriptRunner] = None,
        environment: bool = False,
        flaky_history: Sequence[bool] = (),
        console: Optional[TerminalConsole] = None,
        today: Optional[datetime.date] = None,
        local: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the replay.

        Args:
            project (Path): The folder of the project.
            fingerprint (Optional[str]): The fingerprint of the finding.
            item (Optional[str]): The identifier of the filed item in the project tool.
            target (Optional[str]): The test environment, not told to the script by default.
            build (Optional[str]): The name of the build replayed against, ``BUILD`` by default.
            adapter (Optional[ProjectToolAdapter]): The project-management adapter, the configured one by default.
            runner (Optional[ScriptRunner]): What plays the script, a child process by default.
            environment (bool): Whether to restore the environment first, ignored without a runner.
            flaky_history (Sequence[bool]): The runs of the script, oldest first, where ``True`` means flaky.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            today (Optional[datetime.date]): The day of the replay, the current day by default.
            local (bool): Whether to allow the script to be played outside the isolated runner, refused by default.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.project = project
        self.fingerprint = fingerprint
        self.item = item
        self.target = target
        self.build = build
        self.adapter = adapter
        self.runner = runner
        self.environment = environment
        self.flaky_history = flaky_history
        self.console = console if console else TerminalConsole()
        self.today = today
        self.local = local
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _resolve(self) -> str:
        """Give the fingerprint to replay, read from the filed item when one is given.

        Returns:
            str: The fingerprint.

        Raises:
            SEReplayArgumentInvalid: If neither or both of a fingerprint and an item are given.
            SEReplayItemUnreadable: If the item cannot be read or carries no fingerprint.
        """
        if self.fingerprint is not None and self.item is None:
            return self.fingerprint
        if self.fingerprint is None and self.item is not None:
            adapter = self.adapter
            if adapter is None:
                config = HarnessConfigFile().load(self.project / self.CONFIG_FILE)
                adapter = AdapterLookup().project_tool(config)
            fingerprint = ReplayItem(adapter).fingerprint(self.item)
            self.logger.debug("Resolved the item %s to the fingerprint %s.", self.item, fingerprint)
            return fingerprint
        self.logger.error("A replay needs exactly one of a fingerprint and an item.")
        raise SEReplayArgumentInvalid(
            "A replay needs exactly one of a fingerprint and an item.",
            "Give either the fingerprint of the bug or the item that filed it.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def replay(self) -> ExitCode:
        """Play the stored script of the finding once and print the result lines.

        Returns:
            ExitCode: ``FAILURE`` when the bug was reproduced, ``SUCCESS`` when it was not.

        Raises:
            SEReplayError: If the arguments, the item, the finding, its script, the environment or the missing
                isolation stop the replay.
            SEBugLedgerUnreadable: If the ledger file cannot be read or is refused.
            SEBugLedgerUnwritable: If the ledger file cannot be written.
        """
        self.logger.debug("Resolving the fingerprint off the event loop.")
        fingerprint = await asyncio.to_thread(self._resolve)
        hidden = RunnerSettingsSection().read().credential_variables
        run = QaReplayRunFactory(
            self.project,
            self.project / self.LEDGER_FOLDER,
            self.project / self.SCENARIOS_FOLDER,
            self.project / self.RUNS_FOLDER,
            fingerprint,
            self.build or self.BUILD,
            runner=self.runner,
            environment=self.environment,
            target=self.target,
            hidden=hidden,
            flaky_history=self.flaky_history,
            today=self.today,
            local=self.local,
        ).create()
        if self.local and self.runner is None:
            self.console.text(ReplayText.LOCAL)
        await run.execute()
        for line in run.lines:
            self.console.text(line)
        assert run.replay is not None
        self.logger.info("Replay of %s done: %s.", fingerprint, run.replay.outcome.value)
        return ExitCode.FAILURE if run.replay.outcome == ReplayOutcome.REPRODUCED else ExitCode.SUCCESS
