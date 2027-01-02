"""Carry the open tickets of another harness over to the engine (UC-F2-10, BR-F2-09, D69)."""

from __future__ import annotations

# Standard library imports
import os
from datetime import UTC, datetime
from getpass import getuser
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarrySource, DoneCheck
from hscaffold.model.module.adoption.ticket.live.live import LiveRun
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview
from hscaffold.model.module.adoption.ticket.report.report import CarryReport
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.install import AdoptionInstall
from hscaffold.module.adoption.ticket.exception import (
    SECarryAgentConfirmationError,
    SECarryLiveRunError,
    SECarryWriteError,
)
from hscaffold.module.adoption.ticket.journal.journal import CarriedJournal
from hscaffold.module.adoption.ticket.live.live import LiveRunProbe
from hscaffold.module.adoption.ticket.lookup.lookup import CarryLookup
from hscaffold.module.adoption.ticket.plan.plan import CarriedPlan
from hscaffold.module.adoption.ticket.source.source import TicketSourceReader
from hscaffold.module.adoption.ticket.view.view import CarryView
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class TicketCarry(AsyncRunnable):
    """Carries the open tickets of another harness over: read, check, preview, confirm, back up, write, report.

    Attributes:
        QUESTION (ClassVar[str]): The question asked before the first write.
        COMMAND (ClassVar[str]): The command named on the screen.
        EVENT (ClassVar[str]): The event added to each carried ticket, with ``{source}`` and ``{person}``.
        NO_HARNESS_LINE (ClassVar[str]): The line of a project with no other harness.
        BACKUP_ID_FORMAT (ClassVar[str]): The format of the name of the backup folder.
        AGENT_VARIABLE (ClassVar[str]): The variable that is set, and not empty, in a process started for an agent.
        NOT_CHECKED_LINE (ClassVar[str]): The line of a ticket neither the board nor Git settled, with ``{ticket}``.
        root (Path): The project.
        options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
        console (TerminalConsole): The console everything is printed through.
        board (Optional[ProjectToolAdapter]): The project tool, ``None`` when none is configured.
        host (Optional[GitHostAdapter]): The Git host, ``None`` when none is configured.
        git_dir (Optional[Path]): The Git directory, found from the project when ``None``.
        clock (Callable[[], datetime]): Gives the current UTC time.
        person (str): The person named in the events.
        exit_code (ExitCode): ``SUCCESS`` unless the run sets another.
        preview (Optional[CarryPreview]): The preview, ``None`` until built.
        report (Optional[CarryReport]): The report, ``None`` unless something was written.
        logger (Logger): The logger of the runnable.

    Notes:
        - **Nothing is written on a refusal or a dry run**, and no card, pull request or code file is ever touched.
        - **A failed write restores the backups** and removes the journals of the run.
        - A done ticket is neither shown, written nor listed, and one that neither the board nor Git settled is
          listed and carried by nothing (TKT-23).
    """

    QUESTION: ClassVar[str] = "Carry these tickets over?"
    COMMAND: ClassVar[str] = "adopt --tickets"
    EVENT: ClassVar[str] = TicketSourceReader.CARRIED_EVENT + " by {person}"
    NO_HARNESS_LINE: ClassVar[str] = "No other harness found: nothing to carry over."
    BACKUP_ID_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"
    AGENT_VARIABLE: ClassVar[str] = AdoptionInstall.AGENT_VARIABLE
    NOT_CHECKED_LINE: ClassVar[str] = (
        "{ticket}: neither the board nor Git settled whether it is done, so nothing is carried for it."
    )

    def __init__(
        self,
        root: Path,
        options: AdoptOptions,
        console: Optional[TerminalConsole] = None,
        board: Optional[ProjectToolAdapter] = None,
        host: Optional[GitHostAdapter] = None,
        git_dir: Optional[Path] = None,
        clock: Optional[Callable[[], datetime]] = None,
        person: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the carry-over of one project.

        Args:
            root (Path): The project.
            options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            board (Optional[ProjectToolAdapter]): The project tool, ``None`` when none is configured.
            host (Optional[GitHostAdapter]): The Git host, ``None`` when none is configured.
            git_dir (Optional[Path]): The Git directory, found from the project when ``None``.
            clock (Optional[Callable[[], datetime]]): Gives the current UTC time.
            person (Optional[str]): The person named in the events, the user's login when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.options = options
        self.console = console if console else TerminalConsole()
        self.board = board
        self.host = host
        self.git_dir = git_dir
        self.clock: Callable[[], datetime] = clock if clock else self._now
        self.person = person if person else getuser()
        self.exit_code = ExitCode.SUCCESS
        self.preview: Optional[CarryPreview] = None
        self.report: Optional[CarryReport] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _now(self) -> datetime:
        """Give the current time, the default ``clock``.

        Returns:
            datetime: The time in UTC.
        """
        return datetime.now(UTC)

    def _refuse_live(self, view: CarryView, runs: List[LiveRun]) -> None:
        """Refuse to carry over while a run is live, unless nothing is to be written (BR-F2-09).

        Args:
            view (CarryView): The view that shows the runs.
            runs (List[LiveRun]): The live runs.

        Raises:
            SECarryLiveRunError: If a run is live and this is no dry run.
        """
        if not runs or self.options.dry_run:
            self.logger.debug("%d live runs do not stop the run.", len(runs))
            return
        view.show_live(runs)
        named = ", ".join(f"{run.run} of {run.ticket}" for run in runs)
        self.logger.error("Refused the carry-over: %d runs are live.", len(runs))
        raise SECarryLiveRunError(
            f"A run is live: {named}.",
            "Wait for it to end, or stop it, then run the command again.",
        )

    def _converted(self, reader: TicketSourceReader, tickets: List[CarriedTicket]) -> Dict[str, List[PlanTask]]:
        """Convert the plan of each ticket to carry over.

        Args:
            reader (TicketSourceReader): The reader of the other harness.
            tickets (List[CarriedTicket]): The tickets left to carry over.

        Returns:
            Dict[str, List[PlanTask]]: The tasks of each ticket, by ticket id.

        Raises:
            SECarryUnreadableError: If a plan cannot be read.
            SECarryPlanChangedError: If a plan would not mean the same.
        """
        plans = CarriedPlan()
        converted = {
            ticket.ticket: plans.convert(
                ticket.ticket,
                [{entry.key: entry.value for entry in task.entries} for task in reader.plan_tasks(ticket.ticket)],
            )
            for ticket in tickets
        }
        self.logger.debug("Converted the plans of %d tickets.", len(converted))
        return converted

    def _is_left(self, ticket: CarriedTicket) -> bool:
        """Tell whether a ticket is left to carry over.

        Args:
            ticket (CarriedTicket): The ticket.

        Returns:
            bool: ``True`` when it is known to be open, its stage has something to carry and it is not carried yet.
        """
        return (
            ticket.done != DoneCheck.NOT_CHECKED
            and ticket.stage not in CarryView.NOT_CARRIED_STAGES
            and not ticket.carried
        )

    def _show_unsettled(self, tickets: List[CarriedTicket]) -> List[str]:
        """Write one line per ticket that neither the board nor Git settled.

        Args:
            tickets (List[CarriedTicket]): The tickets of the preview.

        Returns:
            List[str]: The ids of those tickets.
        """
        unsettled = [ticket.ticket for ticket in tickets if ticket.done == DoneCheck.NOT_CHECKED]
        for ticket in unsettled:
            self.console.text(self.NOT_CHECKED_LINE.format(ticket=ticket))
        self.logger.info("%d tickets are not settled as open or done.", len(unsettled))
        return unsettled

    def _reported(
        self, view: CarryView, started: datetime, carried: List[str], backup_folder: Optional[str] = None
    ) -> None:
        """Build the report of the run from its preview, and show it.

        Args:
            view (CarryView): The view that shows the report.
            started (datetime): When the run started.
            carried (List[str]): The ids of the tickets written.
            backup_folder (Optional[str]): The backup folder, ``None`` when nothing was written.
        """
        listed = self.preview.tickets if self.preview else []
        self.report = CarryReport(
            carried=carried,
            skipped=[ticket.ticket for ticket in listed if ticket.ticket not in carried],
            backup_folder=backup_folder,
            duration_ms=int((self.clock() - started).total_seconds() * 1000),
        )
        view.show_report(self.report)
        self.logger.info("Reported %d carried tickets.", len(carried))

    def _refuse_agent(self) -> None:
        """Refuse a ``--yes`` given in a process started for an agent (REQ-T08-04).

        Raises:
            SECarryAgentConfirmationError: If ``--yes`` was given and ``AGENT_VARIABLE`` is set.
        """
        if self.options.assume_yes and os.environ.get(self.AGENT_VARIABLE):
            self.logger.error("An agent gave --yes to the carry-over.")
            raise SECarryAgentConfirmationError(
                "An agent cannot confirm the carry-over with --yes.",
                "Ask a person to run the command and to answer the question.",
            )
        self.logger.debug("The confirmation is open to the caller.")

    def _files(self, reader: TicketSourceReader, tickets: List[CarriedTicket]) -> List[str]:
        """List the files to back up: each ticket folder, and each run state that lies under the project.

        Args:
            reader (TicketSourceReader): The reader of the other harness.
            tickets (List[CarriedTicket]): The tickets to write.

        Returns:
            List[str]: The files, relative to the project root.
        """
        found: List[Path] = []
        for ticket in tickets:
            found += sorted(path for path in (reader.root / ticket.folder).rglob("*") if path.is_file())
            state = reader.git_dir / reader.STATE_FOLDER / ticket.ticket / reader.STATE_FILE
            if state.is_file() and state.is_relative_to(reader.root):
                found.append(state)
        self.logger.debug("%d files are to back up.", len(found))
        return [path.relative_to(reader.root).as_posix() for path in found]

    def _restore(
        self, backup: InstallBackup, backups: List[ReportBackup], journal: CarriedJournal, written: List[str]
    ) -> None:
        """Put the backed up files back and remove the journals of the run.

        Args:
            backup (InstallBackup): The backups of the run.
            backups (List[ReportBackup]): The copies made.
            journal (CarriedJournal): The writer of the journals.
            written (List[str]): The tickets whose journal this run wrote, or started to write.
        """
        restored = backup.restore(backups)
        if len(restored) < len(backups):
            self.logger.warning("Some files are not restored, their copies are in %s.", backup.folder())
        for ticket in written:
            try:
                journal.remove(ticket)
            except SECarryWriteError as error:
                self.logger.warning("The journal of %s is left: %s.", ticket, type(error).__name__)
        self.logger.info("Restored the files of the run.")

    def _write(
        self,
        reader: TicketSourceReader,
        source: CarrySource,
        tickets: List[CarriedTicket],
        plans: Dict[str, List[PlanTask]],
    ) -> InstallBackup:
        """Back up the carried tickets, then write their plan, journal and event.

        Args:
            reader (TicketSourceReader): The reader of the other harness.
            source (CarrySource): The other harness.
            tickets (List[CarriedTicket]): The tickets to write.
            plans (Dict[str, List[PlanTask]]): The converted tasks, by ticket id.

        Returns:
            InstallBackup: The backups of the run.

        Raises:
            SEInstallBackupError: If a file cannot be backed up, before anything else is written.
            SECarryWriteError: If a write fails, the backups being restored.
        """
        backup = InstallBackup(reader.root, self.clock().strftime(self.BACKUP_ID_FORMAT))
        backups = backup.copy(self._files(reader, tickets))
        carried = CarriedPlan()
        journal = CarriedJournal(reader.git_dir, self.clock)
        written: List[str] = []
        try:
            for ticket in tickets:
                folder = reader.root / ticket.folder
                carried.write(folder, ticket.title, plans[ticket.ticket], ticket.stage)
                if journal.needed(ticket) and not journal.location(ticket.ticket).exists():
                    written.append(ticket.ticket)
                journal.write(ticket, plans[ticket.ticket])
                event = self.EVENT.format(source=source.value, person=self.person)
                TicketProgressFile(folder).add_event(event, self.clock())
        except (OSError, SEError) as error:
            self.logger.warning("A write failed with %s, restoring the backups.", type(error).__name__)
            self._restore(backup, backups, journal, written)
            self.logger.error("The carry-over failed with %s.", type(error).__name__)
            raise SECarryWriteError(
                f"The carry-over could not write a ticket, so the backups were restored: {type(error).__name__}.",
                f"Correct the cause, then run the command again. The copies are in {backup.folder()}.",
            ) from error
        self.logger.info("Wrote %d tickets.", len(tickets))
        return backup

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: every file is read by ``run``."""
        self.logger.debug("Nothing to acquire for the carry-over of %s.", self.root)

    async def run(self) -> None:
        """Read and check every ticket, show the preview, then confirm, back up, write and report.

        Raises:
            SECarryLiveRunError: If a run is live and this is no dry run.
            SECarryUnreadableError: If a ticket cannot be read.
            SECarryPlanChangedError: If a plan would not mean the same.
            SECarryAgentConfirmationError: If an agent gives ``--yes``.
            SEInstallBackupError: If a file cannot be backed up.
            SECarryWriteError: If a write fails.
        """
        started = self.clock()
        reader = TicketSourceReader(self.root, self.git_dir)
        source = reader.source()
        if source is None:
            self.console.text(self.NO_HARNESS_LINE)
            self.exit_code = ExitCode.FAILURE
            self.logger.warning("No other harness, so nothing is carried over.")
            return
        view = CarryView(self.console)
        live = LiveRunProbe(reader.git_dir, source, self.clock).live(reader.open_tickets())
        self._refuse_live(view, live)
        tickets = reader.read_all()
        found = await CarryLookup(self.board, self.host, root=self.root).check(tickets)
        left = [ticket for ticket in found.tickets if self._is_left(ticket)]
        plans = self._converted(reader, left)
        self.preview = found.model_copy(update={"live_runs": live})
        view.show_preview(source, self.preview)
        unsettled = self._show_unsettled(self.preview.tickets)
        if not left:
            if unsettled and not self.options.dry_run:
                self._reported(view, started, [])
            else:
                view.show_nothing()
            self.logger.info("Nothing to carry over.")
            return
        if self.options.dry_run:
            self.logger.info("Dry run: nothing written.")
            return
        self._refuse_agent()
        approval = WriteApproval(self.console, self.options.assume_yes)
        stop = approval.settle(approval.confirm(self.QUESTION), self.COMMAND)
        if stop is not None:
            self.exit_code = stop
            self.logger.info("The carry-over was not confirmed.")
            return
        backup = self._write(reader, source, left, plans)
        self._reported(view, started, [ticket.ticket for ticket in left], backup.folder())

    async def close(self) -> None:
        """Release nothing, safely after a failed ``initialize``."""
        self.logger.debug("Nothing to release for the carry-over.")
