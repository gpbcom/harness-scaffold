from __future__ import annotations

# Standard library imports
import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from re import fullmatch
from typing import Awaitable, Callable, ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.progress.entry.entry import ProgressEntryReader
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.engine.orchestrator.run.progress.watch.factory.factory import ProgressWatchFactory
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.exception import SETicketProgressError, SETicketProgressNoJournal
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class TicketStatus(TicketFlow):
    """The flow of ``hscaffold ticket status``: the report once, the watch and the hand stop (UC-F5-10).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, below the root.
        SPECS_FOLDER (ClassVar[str]): The folder of the specifications, below the root.
        ID_PATTERN (ClassVar[str]): The form of a ticket ID.
        STOPPED_EVENT (ClassVar[str]): The event of ``PROGRESS.md`` for a run stopped by hand.
        NO_REASON (ClassVar[str]): The reason written when the person gives none.
        NO_RUN_TEXT (ClassVar[str]): What is printed when no run has a journal.
        USAGE_TEXT (ClassVar[str]): What is printed when ``--stopped`` and ``--run`` are not given together.
        TICKET_FILE (ClassVar[str]): The file of a ticket whose first line holds its title.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        meter (MachineMeter): What the report reads of the machine.
        pulls (Optional[PullRequestSource]): The pull requests of the tickets, ``None`` for no section.
        sleep (Callable[[float], Awaitable[None]]): Waits between two rounds of the watch.
        clock (Callable[[], datetime]): The clock, in UTC.
        reader (ProgressEntryReader): Reads the files that may disappear.
        logger (Logger): The logger of the flow.

    Notes:
        - **Neither the reason of a stop nor any ticket text is logged.**
    """

    STOPPED_EVENT: ClassVar[str] = "Run stopped by hand: {reason}"
    NO_REASON: ClassVar[str] = "no reason given"
    NO_RUN_TEXT: ClassVar[str] = "No run has a journal."
    USAGE_TEXT: ClassVar[str] = "Give --run with --stopped, and --run only with --stopped."
    TICKET_FILE: ClassVar[str] = "TICKET.md"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        meter: Optional[MachineMeter] = None,
        pulls: Optional[PullRequestSource] = None,
        sleep: Optional[Callable[[float], Awaitable[None]]] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            meter (Optional[MachineMeter]): The meter of the machine, when ``None`` one that reads the volume of the
                folder that holds the worktrees.
            pulls (Optional[PullRequestSource]): The pull requests of the tickets, ``None`` for no section.
            sleep (Optional[Callable[[float], Awaitable[None]]]): Waits, ``asyncio.sleep`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The clock, the current time in UTC when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.meter = meter if meter else MachineMeter(temp_folder=WorktreeFolder(root, "").path)
        self.pulls = pulls
        self.sleep = sleep if sleep else asyncio.sleep
        self.clock = clock if clock else self._utc_now
        self.reader = ProgressEntryReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _utc_now(self) -> datetime:
        """Return the current time in UTC.

        Returns:
            datetime: The current time, timezone-aware.
        """
        return datetime.now(UTC)

    def _common_folder(self) -> Path:
        """Find the common Git folder, which holds the journals of every worktree.

        Returns:
            Path: The resolved common Git folder.

        Raises:
            SEGitError: When Git cannot run or the root is in no repository.

        Notes:
            - Git runs in its own thread and event loop, so that this works inside and outside a running loop.
        """
        call = GitProcess().call(["rev-parse", "--git-common-dir"], self.root)
        with ThreadPoolExecutor(max_workers=1) as pool:
            output = pool.submit(asyncio.run, call).result()
        self.logger.debug("Found the common Git folder of %s.", self.root)
        return (self.root / output.strip()).resolve()

    def _title(self, ticket_id: str) -> str:
        """Read the title of a ticket from the first line of its ``TICKET.md``.

        Args:
            ticket_id (str): The ticket.

        Returns:
            str: The text after ``<ID>: ``, the ID when there is none.
        """
        path = self.folder(ticket_id) / self.TICKET_FILE
        if not path.is_file():
            self.logger.debug("%s has no %s.", ticket_id, self.TICKET_FILE)
            return ticket_id
        try:
            text = self.reader.text(path)
        except UnicodeDecodeError as error:
            self.logger.warning("Left out the title of %s: %s.", ticket_id, type(error).__name__)
            return ticket_id
        first = text.partition("\n")[0] if text else ""
        title = first.partition(f"{ticket_id}: ")[2].strip()
        self.logger.debug("Looked for the title of %s.", ticket_id)
        return title if title else ticket_id

    def _journal_ids(self, common: Path) -> List[str]:
        """List the tickets that have a journal folder.

        Args:
            common (Path): The common Git folder.

        Returns:
            List[str]: The IDs, sorted. A folder whose name is no ticket ID is left out.
        """
        folders = self.reader.folders(common / JournalRecorder.FOLDER_NAME)
        found = sorted(folder.name for folder in folders if fullmatch(self.ID_PATTERN, folder.name))
        self.logger.debug("Found %d journal folders.", len(found))
        return found

    def _source(
        self, common: Path, ticket_id: str, config: Optional[OrchestratorConfig]
    ) -> Optional[JournalProgressSource]:
        """Build the progress source of one ticket.

        Args:
            common (Path): The common Git folder.
            ticket_id (str): The ticket.
            config (Optional[OrchestratorConfig]): The orchestrator section, the defaults when ``None``.

        Returns:
            Optional[JournalProgressSource]: The source, ``None`` when the journal or the plan cannot be read.
        """
        recorder = JournalRecorder(common, ticket_id, clock=self.clock)
        if self.reader.read(str(recorder.location()), recorder.journal) is None:
            self.logger.warning("Left out %s: it has no journal that can be read.", ticket_id)
            return None
        plan = TicketPlanFile(self.folder(ticket_id))
        try:
            tasks, waves = plan.tasks(), plan.waves()
        except SETicketPlanUnreadable as error:
            self.logger.warning("Left out %s: %s.", ticket_id, type(error).__name__)
            return None
        self.logger.debug("Built the source of %s.", ticket_id)
        return JournalProgressSource(recorder, self._title(ticket_id), tasks, waves, config=config, now=self.clock)

    ############################
    # Publicly Exposed Methods #
    ############################

    def record_stop(self, ticket_id: str, reason: Optional[str]) -> None:
        """Record the stop of a run by hand, in its journal and in ``PROGRESS.md``.

        Args:
            ticket_id (str): The ticket of the run.
            reason (Optional[str]): Why the person stopped it, none when ``None``.

        Raises:
            SETicketIdInvalid: When the ticket ID is not valid.
            SETicketProgressNoJournal: When the ticket has no journal.
            SEJournalError: When the journal cannot be read or written.
            SEGitError: When Git cannot run.
        """
        identifier = self.ticket_id(ticket_id)
        recorder = JournalRecorder(self._common_folder(), identifier, clock=self.clock)
        if not recorder.exists():
            self.logger.error("%s has no journal, so no stop is recorded.", identifier)
            raise SETicketProgressNoJournal(f"{identifier} has no journal.", "Give the ID of a ticket that has run.")
        recorder.record_event(JournalEventKind.STOP, by="person", reason=reason)
        event = self.STOPPED_EVENT.format(reason=reason if reason else self.NO_REASON)
        TicketProgressFile(self.folder(identifier)).add_event(event, self.clock())
        self.logger.info("Recorded the hand stop of %s.", identifier)

    def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]:
        """Build the progress sources of the runs to report.

        Args:
            refs (Optional[List[str]]): The ticket IDs, every ticket with a journal folder when ``None`` or empty.

        Returns:
            List[JournalProgressSource]: One source per ticket, those without a readable journal or plan left out.

        Raises:
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketIdInvalid: When a ref is not a ticket ID.
            SEGitError: When Git cannot run.
        """
        config = self.harness().orchestrator
        common = self._common_folder()
        identifiers = [self.ticket_id(ref) for ref in refs] if refs else self._journal_ids(common)
        built = [self._source(common, identifier, config) for identifier in identifiers]
        found = [source for source in built if source is not None]
        self.logger.info("Built %d progress sources of %d tickets.", len(found), len(identifiers))
        return found

    async def status(
        self,
        refs: Optional[List[str]] = None,
        watch: bool = False,
        stopped: bool = False,
        run: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> ExitCode:
        """Print the report of the runs once, follow them, or record a hand stop and report that run.

        Args:
            refs (Optional[List[str]]): The ticket IDs, every ticket with a journal when ``None``.
            watch (bool): Whether to follow the runs until they end.
            stopped (bool): Whether the person stopped the run of ``run`` by hand.
            run (Optional[str]): The ticket stopped by hand, only with ``stopped``.
            reason (Optional[str]): Why it was stopped.

        Returns:
            ExitCode: ``USAGE`` when ``stopped`` and ``run`` are not given together, ``FAILURE`` when the stop cannot
            be recorded or a watched run failed, else ``SUCCESS``.

        Raises:
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketIdInvalid: When a ticket ID is not valid.
            SEGitError: When Git cannot run.
        """
        if stopped != (run is not None):
            self.console.text(self.USAGE_TEXT)
            self.logger.info("Refused --stopped and --run given one without the other.")
            return ExitCode.USAGE
        if run is not None:
            try:
                self.record_stop(run, reason)
            except SETicketProgressError as error:
                self.console.line(LineKind.FAILED, f"{error.cause} {error.action}")
                self.logger.warning("The hand stop was not recorded: %s.", type(error).__name__)
                return ExitCode.FAILURE
            refs = [run]
        sources = self.sources(refs)
        if not sources:
            self.console.text(self.NO_RUN_TEXT)
            self.logger.info("No run to report.")
            return ExitCode.SUCCESS
        printer = ProgressReportPrinter(self.console)
        reporters = [ProgressReporter(source, self.meter, printer, source.config) for source in sources]
        if not watch:
            for reporter in reporters:
                reporter.report_now()
            self.logger.info("Reported %d runs.", len(reporters))
            return ExitCode.SUCCESS
        merged = DoneTickets(self.root, self.harness().git.development_branch).merged
        watcher = ProgressWatchFactory(
            reporters, sources, self.console, self.pulls, merged, sources[0].config, self.sleep
        ).create()
        await watcher.execute()
        self.logger.info("Watched %d runs.", len(sources))
        return watcher.exit_code
