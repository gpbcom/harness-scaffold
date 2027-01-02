from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.module.adoption.ticket.enums import CarrySource
from hscaffold.model.module.adoption.ticket.live.live import LiveRun


class LiveRunProbe:
    """Tells the live runs of the other harness and of the engine (BR-F2-09, UC-F2-10 A2).

    Attributes:
        QUIET_S (ClassVar[int]): A run whose state has not changed for this long counts as stopped.
        STATE_FOLDER (ClassVar[str]): The folder of the other harness's run states, in the Git directory.
        JOURNAL_FOLDER (ClassVar[str]): The folder of the engine's journals, in the Git directory.
        git_dir (Path): The Git directory.
        source (CarrySource): The other harness.
        clock (Callable[[], datetime]): Gives the current time.
        logger (Logger): The logger of the probe.

    Notes:
        - Only files are read: no process is asked and no transcript is read.
    """

    QUIET_S: ClassVar[int] = 1200
    STATE_FOLDER: ClassVar[str] = "erp"
    JOURNAL_FOLDER: ClassVar[str] = "hscaffold"

    def __init__(
        self,
        git_dir: Path,
        source: CarrySource,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the probe of one Git directory.

        Args:
            git_dir (Path): The Git directory.
            source (CarrySource): The other harness.
            clock (Optional[Callable[[], datetime]]): Gives the current time, ``datetime.now(UTC)`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.git_dir = git_dir
        self.source = source
        self.clock: Callable[[], datetime] = clock if clock else self._now
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _now(self) -> datetime:
        """Give the current time.

        Returns:
            datetime: The time, in UTC.
        """
        return datetime.now(UTC)

    def _changed(self, path: Path) -> Optional[datetime]:
        """Give the time a file last changed.

        Args:
            path (Path): The file.

        Returns:
            Optional[datetime]: The time in UTC, ``None`` when the file is gone.
        """
        try:
            return datetime.fromtimestamp(path.stat().st_mtime, UTC)
        except FileNotFoundError:
            self.logger.debug("%s is gone.", path)
            return None

    def _state_run(self, ticket: str) -> Optional[LiveRun]:
        """Tell whether the other harness's run state of a ticket changed recently.

        Args:
            ticket (str): The ticket id.

        Returns:
            Optional[LiveRun]: The live run, ``None`` when the state is quiet or absent.
        """
        folder = self.git_dir / self.STATE_FOLDER / ticket
        times = [self._changed(path) for path in folder.rglob("*") if path.is_file()]
        newest = max((moment for moment in times if moment), default=None)
        if newest is None or self.clock() - newest >= timedelta(seconds=self.QUIET_S):
            self.logger.debug("No recent change of the run state of %s.", ticket)
            return None
        self.logger.info("A run of %s is live in %s.", ticket, folder)
        return LiveRun(ticket=ticket, source=self.source, run=folder.as_posix(), changed=newest)

    def _journal_run(self, ticket: str) -> Optional[LiveRun]:
        """Tell whether the engine's journal of a ticket ends with a run that has not stopped.

        Args:
            ticket (str): The ticket id.

        Returns:
            Optional[LiveRun]: The live run, ``None`` when the journal is absent or its run is over.

        Notes:
            - An unreadable journal counts as live.
        """
        recorder = JournalRecorder(self.git_dir, ticket)
        path = self.git_dir / self.JOURNAL_FOLDER / ticket / JournalRecorder.FILE_NAME
        try:
            journal = recorder.journal()
        except SEJournalUnreadable:
            self.logger.warning("The journal %s cannot be read, so its run counts as live.", path)
        else:
            events = journal.events if journal else []
            if not events or events[-1].kind not in (JournalEventKind.LAUNCH, JournalEventKind.START):
                self.logger.debug("The journal of %s shows no run.", ticket)
                return None
        self.logger.info("A run of %s is live in %s.", ticket, path)
        changed = self._changed(path) or self.clock()
        return LiveRun(ticket=ticket, source=self.source, run=path.as_posix(), changed=changed)

    ############################
    # Publicly Exposed Methods #
    ############################

    def live(self, tickets: Sequence[str]) -> List[LiveRun]:
        """List the live runs of some tickets.

        Args:
            tickets (Sequence[str]): The ticket ids.

        Returns:
            List[LiveRun]: One run per live ticket, in the order of ``tickets``.
        """
        runs: List[LiveRun] = []
        for ticket in tickets:
            run = self._state_run(ticket) or self._journal_run(ticket)
            if run:
                runs.append(run)
        self.logger.info("%d of %d tickets have a live run.", len(runs), len(tickets))
        return runs
