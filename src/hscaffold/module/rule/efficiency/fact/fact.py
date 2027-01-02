from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.brief.report.report import UntrustedReport
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.model.module.ticket.timing.total.total import AgentTotal
from hscaffold.module.rule.efficiency.exception import (
    SEEfficiencyPhaseInvalidError,
    SEEfficiencyPhaseUnknownError,
)
from hscaffold.module.rule.exception import SERuleConfigRefusedError
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.timing.timing import TicketTimings


class PhaseFactsReader:
    """Collects the facts of a phase from the repository and the call journal, the same way at each read.

    Attributes:
        PHASE_PATTERN (ClassVar[str]): The pattern of a phase, ``P`` and its number.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        CONFIG_FILE (ClassVar[str]): The configuration file, from the root.
        APPROVED_EVENT (ClassVar[str]): The start of the event of the plan's approval.
        STARTED_EVENT (ClassVar[str]): The start of the event of the start of a build run.
        HELD_EVENT (ClassVar[str]): The start of the event of a hold, before its reason.
        root (Path): The project root.
        roadmap (Roadmap): The roadmap that lists the tickets of a phase.
        done (Optional[DoneTickets]): The definition of done given, else built at each read from ``harness.yaml``.
        journal (CallJournal): The journal of the one-off calls of the project.
        logger (Logger): The logger of the class.

    Notes:
        - **No ticket text or brief is logged**, only counts and identifiers.
        - A journal line that names a ticket counts with it, under its agent kind, and each call once.
        - A figure that PROGRESS.md does not hold is ``None``, meaning not known.
        - The pull-request figures are never known, as no host is read.
    """

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    APPROVED_EVENT: ClassVar[str] = "Plan approved"
    STARTED_EVENT: ClassVar[str] = "Build run started"
    HELD_EVENT: ClassVar[str] = "Held by the start rule: "

    def __init__(
        self,
        root: Path,
        roadmap: Optional[Roadmap] = None,
        done: Optional[DoneTickets] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            roadmap (Optional[Roadmap]): The roadmap to use, a new one when ``None``.
            done (Optional[DoneTickets]): The definition of done to use, one on the configured branch when ``None``.
            journal (Optional[CallJournal]): The journal to read, the one of the project when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.done = done
        self.journal = journal if journal else CallJournal(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _done(self) -> DoneTickets:
        """Give the definition of done, on the development branch of ``harness.yaml`` unless one was given.

        Returns:
            DoneTickets: The definition given, else one reading the merged tickets of ``git.development-branch``.

        Raises:
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
        """
        if self.done is not None:
            return self.done
        path = self.root / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SERuleConfigRefusedError(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        branch = config.git.development_branch
        self.logger.debug("Reading the merged tickets from %s.", branch)
        return DoneTickets(self.root, branch)

    def _tokens(self, totals: List[AgentTotal], records: List[CallRecord]) -> Optional[List[CountGroup]]:
        """Sum the tokens of the PROGRESS.md totals and of the journal calls, by agent kind then model.

        Args:
            totals (List[AgentTotal]): The totals of PROGRESS.md, one per agent kind.
            records (List[CallRecord]): The journal calls of the ticket.

        Returns:
            Optional[List[CountGroup]]: The tokens, ``None`` when there is nothing to count or any is not known.
        """
        parts = [(total.agent, total.tokens) for total in totals]
        parts += [(record.kind.value, record.tokens) for record in records]
        found: Dict[str, Dict[str, int]] = {}
        for kind, counts in parts:
            if counts is None:
                self.logger.debug("The tokens of a call of the kind %s are not known.", kind)
                return None
            own = found.setdefault(kind, {})
            for entry in counts:
                own[entry.key] = own.get(entry.key, 0) + entry.count
        self.logger.debug("Summed the tokens of %d agent kinds.", len(found))
        groups = [
            CountGroup(key=kind, counts=[CountEntry(key=model, count=count) for model, count in own.items()])
            for kind, own in found.items()
        ]
        return groups if parts else None

    def _queue(self, progress: TicketProgressFile) -> Tuple[Optional[int], List[str]]:
        """Read how long an approved ticket waited for its first build run, and why it was held.

        Args:
            progress (TicketProgressFile): The progress file of the ticket.

        Returns:
            Tuple[Optional[int], List[str]]: The seconds from the first approval to the first start at or after it,
            ``None`` when either is missing, then the reasons of the holds in between, in order and each once.
        """
        approvals = progress.stamped(self.APPROVED_EVENT)
        if not approvals:
            self.logger.debug("No approval in %s.", progress.path)
            return None, []
        approved = approvals[0][0]
        starts = [moment for moment, _ in progress.stamped(self.STARTED_EVENT) if moment >= approved]
        started = starts[0] if starts else None
        reasons: List[str] = []
        for moment, text in progress.stamped(self.HELD_EVENT):
            reason = text[len(self.HELD_EVENT) :].strip()
            held = moment >= approved and (started is None or moment < started)
            if held and reason and reason not in reasons:
                reasons.append(reason)
        waited_s = None if started is None else int((started - approved).total_seconds())
        self.logger.debug("Read %d hold reasons from %s.", len(reasons), progress.path)
        return waited_s, reasons

    ############################
    # Publicly Exposed Methods #
    ############################

    def phase(self, text: str) -> str:
        """Check that a text is a phase.

        Args:
            text (str): The text, as ``P5``.

        Returns:
            str: The text, stripped.

        Raises:
            SEEfficiencyPhaseInvalidError: If the text is not ``P`` and a number.
        """
        phase = text.strip()
        if not re.match(self.PHASE_PATTERN, phase):
            self.logger.error("The phase is not written as P and a number.")
            raise SEEfficiencyPhaseInvalidError(
                "The phase is not written as P and a number.",
                "Write the phase as P5, for example.",
            )
        self.logger.debug("Checked the phase %s.", phase)
        return phase

    def ticket_ids(self, phase: str) -> List[str]:
        """List the roadmap tickets of a phase.

        Args:
            phase (str): The phase, as ``P5``.

        Returns:
            List[str]: The ticket IDs, sorted by phase number then ticket number.

        Raises:
            SEEfficiencyPhaseUnknownError: If the roadmap holds no ticket of the phase.
        """
        number = int(phase[1:])
        found = [item for item in self.roadmap.ids() if int(item[1:].split(".")[0]) == number]
        if not found:
            self.logger.error("The roadmap holds no ticket of %s.", phase)
            raise SEEfficiencyPhaseUnknownError(
                f"The roadmap holds no ticket of {phase}.",
                "Check the phase against the phase pages of the roadmap.",
            )
        ordered = sorted(found, key=lambda item: int(item.split(".")[1]))
        self.logger.info("Found %d tickets in %s.", len(ordered), phase)
        return ordered

    def journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]:
        """Give the journal lines that name a ticket, each call once.

        Args:
            ticket_id (str): The ticket ID.
            records (List[CallRecord]): The lines of the journal.

        Returns:
            List[CallRecord]: The first line of each call of the ticket, in journal order.
        """
        found: Dict[str, CallRecord] = {}
        for record in records:
            if record.ticket == ticket_id:
                found.setdefault(record.call, record)
        self.logger.debug("Found %d journal calls of %s.", len(found), ticket_id)
        return list(found.values())

    def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts:
        """Read the facts of one ticket from its PROGRESS.md and the call journal.

        Args:
            ticket_id (str): The ticket ID.
            done (bool): Whether the ticket is done.
            records (Optional[List[CallRecord]]): The lines of the journal, read from ``journal`` when ``None``.

        Returns:
            TicketFacts: The facts, each figure ``None`` when not known.

        Raises:
            SECallJournalUnreadable: If the journal cannot be read.
        """
        folder = self.root / self.TICKETS_FOLDER / ticket_id
        timings = TicketTimings(folder)
        calls = timings.calls()
        journalled = self.journal_calls(ticket_id, self.journal.read() if records is None else records)
        count = len(calls) + len(journalled)
        totals = timings.totals(calls)
        agent_time_s: Optional[int] = None
        if count:
            agent_time_s = sum(total.duration_s for total in totals)
            agent_time_s += sum(int((item.ended - item.started).total_seconds()) for item in journalled)
        costs = [item.cost for item in journalled if item.cost is not None]
        cost = sum(costs) if journalled and len(costs) == len(journalled) else None
        progress = TicketProgressFile(folder)
        events = progress.events()
        approval_to_start_s, held_reasons = self._queue(progress)
        self.logger.debug("Read %d calls and %d events of %s.", count, len(events), ticket_id)
        return TicketFacts.model_validate(
            {
                "ticket": ticket_id,
                "done": done,
                "calls": count,
                "agent-time-s": agent_time_s,
                "tokens": self._tokens(totals, journalled),
                "events": events,
                "untrusted-runs": UntrustedReport().runs(events),
                "pull-request-open-s": None,
                "cost": cost,
                "approval-to-start-s": approval_to_start_s,
                "held-reasons": held_reasons,
            }
        )

    async def read(self, phase: str) -> PhaseFacts:
        """Read the facts of a phase.

        Args:
            phase (str): The phase, as ``P5``.

        Returns:
            PhaseFacts: The facts of its tickets in ID order, with no host available.

        Raises:
            SEEfficiencyPhaseInvalidError: If the text is not a phase.
            SEEfficiencyPhaseUnknownError: If the roadmap holds no ticket of the phase.
            SECallJournalUnreadable: If the journal cannot be read.
        """
        checked = self.phase(phase)
        ids = self.ticket_ids(checked)
        finished: Set[str] = await self._done().done()
        records = self.journal.read()
        tickets = [self.ticket(item, item in finished, records) for item in ids]
        self.logger.info("Read the facts of %d tickets of %s.", len(tickets), checked)
        return PhaseFacts.model_validate({"phase": checked, "tickets": tickets, "host-available": False})
