from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.core.exception.base_exceptions import SEError, SEInvalidModelException
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap


class StartPhaseGate:
    """The gate of the start rule that waits for the efficiency report of the phase before a ticket's own.

    Attributes:
        REASON (ClassVar[str]): The refusal, with the done phase whose report is missing or not valid.
        root (Path): The main checkout.
        required (bool): Whether the gate refuses at all.
        roadmap (Roadmap): The roadmap that lists the tickets of a phase.
        report (EfficiencyReportFile): The report files.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        logger (Logger): The logger of the class.
    """

    REASON: ClassVar[str] = (
        "Phase {phase} is done, but its efficiency report is missing or not valid. "  # noqa: E501
        "Write it, then check it with hscaffold rule efficiency check --phase {phase}."
    )

    def __init__(
        self,
        root: Path,
        required: bool = True,
        roadmap: Optional[Roadmap] = None,
        report: Optional[EfficiencyReportFile] = None,
        reader: Optional[PhaseFactsReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The main checkout.
            required (bool): Whether the gate refuses at all.
            roadmap (Optional[Roadmap]): The roadmap to use, a new one when ``None``.
            report (Optional[EfficiencyReportFile]): The report files, new ones when ``None``.
            reader (Optional[PhaseFactsReader]): The facts reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.required = required
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.reader = reader if reader else PhaseFactsReader(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def previous(self, ticket_id: str) -> Optional[str]:
        """Give the phase before the phase of a ticket.

        Args:
            ticket_id (str): The ticket ID, as ``T2.01``.

        Returns:
            Optional[str]: The phase, as ``P1``, or ``None`` for a ticket of the first phase.
        """
        number = int(ticket_id[1:].split(".")[0])
        previous = f"P{number - 1}" if number > 0 else None
        self.logger.debug("The phase before the one of %s: %s.", ticket_id, previous)
        return previous

    def tickets(self, phase: str, done: Set[str]) -> List[str]:
        """List the tickets of a phase, from the roadmap and from the done tickets.

        Args:
            phase (str): The phase, as ``P1``.
            done (Set[str]): The done tickets, of any phase.

        Returns:
            List[str]: The ticket IDs of the phase, once each, sorted by ticket number.
        """
        try:
            listed = self.roadmap.ids()
        except SETicketRoadmapUnreadable as error:
            self.logger.warning("The roadmap cannot be read: %s.", type(error).__name__)
            listed = []
        prefix = f"T{phase[1:]}."
        found = {item for item in done.union(listed) if item.startswith(prefix)}
        self.logger.debug("Found %d tickets in %s.", len(found), phase)
        return sorted(found, key=lambda item: int(item[len(prefix) :]))

    async def valid(self, phase: str) -> bool:
        """Tell whether a phase has an efficiency report that passes its check.

        Args:
            phase (str): The phase, as ``P1``.

        Returns:
            bool: ``True`` when the report exists and its check finds nothing.

        Notes:
            - A report whose facts cannot be read is not valid.
        """
        if not self.report.exists(phase):
            self.logger.debug("%s has no efficiency report.", phase)
            return False
        check = EfficiencyReportCheck(self.root, TerminalConsole(), self.reader)
        try:
            findings = check.findings(self.report.read(phase), await self.reader.read(phase))
        except (SEError, SEInvalidModelException) as error:
            self.logger.warning("The efficiency report of %s cannot be checked: %s.", phase, type(error).__name__)
            return False
        self.logger.debug("The efficiency report of %s has %d findings.", phase, len(findings))
        return not findings

    async def reason(self, row: RoadmapTicketRow, done: Set[str]) -> Optional[str]:
        """Say why a ticket cannot start because of the phase before its own.

        Args:
            row (RoadmapTicketRow): The row of the ticket.
            done (Set[str]): The done tickets.

        Returns:
            Optional[str]: The refusal when that phase is done without a valid report, else ``None``.
        """
        phase = self.previous(row.id) if self.required else None
        if phase is None:
            self.logger.debug("No efficiency report is waited for before %s.", row.id)
            return None
        tickets = self.tickets(phase, done)
        if not tickets or not done.issuperset(tickets) or await self.valid(phase):
            self.logger.debug("%s does not hold %s back.", phase, row.id)
            return None
        self.logger.info("%s waits for the efficiency report of %s.", row.id, phase)
        return self.REASON.format(phase=phase)
