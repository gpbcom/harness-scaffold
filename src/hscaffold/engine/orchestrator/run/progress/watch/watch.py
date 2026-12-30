from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Awaitable, Callable, ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError, SEProgressWatchInvalid
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.pull.pull import PullRequestCounter
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus


class ProgressWatch(AsyncRunnable):
    """Print the report of each run every interval, and follow each run until it really ends (REQ-T06-29).

    Attributes:
        STALLED_TEXT (ClassVar[str]): What is said of a stalled run.
        OVER_TEXT (ClassVar[str]): What is said when every run is over.
        reporters (Sequence[ProgressReporter]): Prints the report of each run, in the order of the sources.
        sources (Sequence[JournalProgressSource]): The journal source of each run.
        console (TerminalConsole): The writer of the lines beside the reports.
        pulls (Optional[PullRequestSource]): The pull requests of the tickets, ``None`` for no section.
        merged (Optional[Callable[[], Awaitable[Set[str]]]]): Reads the ids of the merged tickets.
        config (OrchestratorConfig): Holds the report interval.
        sleep (Callable[[float], Awaitable[None]]): Waits between two rounds.
        counter (PullRequestCounter): Writes the line of a pull request.
        logger (Logger): The logger of the watch.
        exit_code (ExitCode): The failure code when a run failed, else the success code.
        rounds (int): How many rounds were run.
        statuses (List[RunStatus]): The status of each run read in the last round.

    Notes:
        - **It never ends while a run is live or stalled.**
        - A run whose status cannot be read counts as over and is not reported.
    """

    STALLED_TEXT: ClassVar[str] = (
        "Run {ticket} is stalled: its journal has not changed for {minutes} minutes and no agent of it works."
    )
    OVER_TEXT: ClassVar[str] = "Every run has ended, been stopped or been merged."

    def __init__(
        self,
        reporters: Sequence[ProgressReporter],
        sources: Sequence[JournalProgressSource],
        console: TerminalConsole,
        pulls: Optional[PullRequestSource] = None,
        merged: Optional[Callable[[], Awaitable[Set[str]]]] = None,
        config: Optional[OrchestratorConfig] = None,
        sleep: Optional[Callable[[float], Awaitable[None]]] = None,
        counter: Optional[PullRequestCounter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the watch.

        Args:
            reporters (Sequence[ProgressReporter]): One for each source, in the order of the sources.
            sources (Sequence[JournalProgressSource]): The journal source of each run.
            console (TerminalConsole): The writer of the lines beside the reports.
            pulls (Optional[PullRequestSource]): The pull requests of the tickets, ``None`` for no section.
            merged (Optional[Callable[[], Awaitable[Set[str]]]]): Reads the merged ticket ids, ``None`` for none.
            config (Optional[OrchestratorConfig]): The configuration, the default one when ``None``.
            sleep (Optional[Callable[[float], Awaitable[None]]]): Waits, ``asyncio.sleep`` when ``None``.
            counter (Optional[PullRequestCounter]): Writes the pull request lines, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.reporters = reporters
        self.sources = sources
        self.console = console
        self.pulls = pulls
        self.merged = merged
        self.config = config if config else OrchestratorConfig()
        self.sleep = sleep if sleep else asyncio.sleep
        self.counter = counter if counter else PullRequestCounter()
        self.logger = logger if logger else getLogger(__name__)
        self.exit_code: ExitCode = ExitCode.SUCCESS
        self.rounds: int = 0
        self.statuses: List[RunStatus] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_statuses(self, merged_ids: Set[str]) -> List[Tuple[ProgressReporter, RunStatus]]:
        """Read the status of each run, leaving out those that cannot be read.

        Args:
            merged_ids (Set[str]): The ids of the merged tickets.

        Returns:
            List[Tuple[ProgressReporter, RunStatus]]: The reporter and the status of each run read.
        """
        read: List[Tuple[ProgressReporter, RunStatus]] = []
        for reporter, source in zip(self.reporters, self.sources, strict=True):
            source.merged = source.recorder.ticket in merged_ids
            try:
                read.append((reporter, source.status()))
            except SEProgressSourceError as error:
                self.logger.warning("Left out the run of %s: %s.", source.recorder.ticket, type(error).__name__)
        self.logger.debug("Read the status of %d runs.", len(read))
        return read

    def _print_pulls(self) -> None:
        """Print the line of each pull request, leaving the section out when the host cannot be read."""
        if self.pulls is None:
            self.logger.debug("No pull request source.")
            return
        try:
            lines = self.pulls.read()
        except SEProgressSourceError as error:
            self.logger.warning("Left out the pull requests: %s.", type(error).__name__)
            return
        for line in lines:
            self.console.write(self.counter.text(line))
        self.logger.debug("Printed %d pull request lines.", len(lines))

    def _print_stalled(self, statuses: Sequence[RunStatus]) -> None:
        """Say which runs are stalled, and for how long.

        Args:
            statuses (Sequence[RunStatus]): The status of each run.
        """
        for status in statuses:
            if status.state is RunWatchState.STALLED:
                minutes = int((status.silent_s or 0.0) // 60)
                self.console.write(self.STALLED_TEXT.format(ticket=status.ticket_id, minutes=minutes))
                self.logger.info("Said that the run of %s is stalled.", status.ticket_id)

    def _is_over(self) -> bool:
        """Tell whether every run of the last round is over, and set the exit code when it is.

        Returns:
            bool: ``True`` when no run read is live or stalled.
        """
        if not all(status.is_over() for status in self.statuses):
            self.logger.debug("A run is still going after round %d.", self.rounds)
            return False
        self.console.write(self.OVER_TEXT)
        failed = any(status.state is RunWatchState.FAILED for status in self.statuses)
        self.exit_code = ExitCode.FAILURE if failed else ExitCode.SUCCESS
        self.logger.info("Every run is over after %d rounds.", self.rounds)
        return True

    async def _merged_ids(self) -> Set[str]:
        """Read the ids of the merged tickets.

        Returns:
            Set[str]: The ids, empty when there is no reader.
        """
        if self.merged is None:
            return set()
        ids = await self.merged()
        self.logger.debug("Read %d merged tickets.", len(ids))
        return ids

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check the reporters against the sources and arm each reporter.

        Raises:
            SEProgressWatchInvalid: When there are not as many reporters as sources.
        """
        if len(self.reporters) != len(self.sources):
            self.logger.error("The watch has %d reporters for %d sources.", len(self.reporters), len(self.sources))
            raise SEProgressWatchInvalid(
                f"The watch has {len(self.reporters)} reporters for {len(self.sources)} sources.",
                "Give one reporter for each source.",
            )
        for reporter in self.reporters:
            reporter.arm()
        self.logger.debug("Armed %d reporters.", len(self.reporters))

    async def run(self) -> None:
        """Run one round per interval until every run is over."""
        while True:
            read = self._read_statuses(await self._merged_ids())
            for reporter, _ in read:
                reporter.report_now()
            self._print_pulls()
            statuses = [status for _, status in read]
            self._print_stalled(statuses)
            self.statuses = statuses
            self.rounds += 1
            if self._is_over():
                self.logger.info("Watched %d runs to their end.", len(self.sources))
                return
            await self.sleep(self.config.report_interval_s)

    async def close(self) -> None:
        """Release nothing: the watch holds no resource."""
        self.logger.debug("Closed the progress watch.")
