from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.ticket.phase.end.end import PhaseEnd


class EfficiencyCollection(RulesFlow):
    """The collection of the facts of a phase, printed as lines or as JSON, then the phase-end step.

    Attributes:
        NOT_KNOWN (ClassVar[str]): What is printed for a figure that is not known.
        PHASE_LINE (ClassVar[str]): The first line, about the phase.
        TICKET_LINE (ClassVar[str]): The line of each ticket.
        HOST_LINE (ClassVar[str]): The line printed when no Git host adapter is available.
        APPROVAL_PART (ClassVar[str]): The part of a ticket's line about its wait for the first build run.
        HELD_PART (ClassVar[str]): The part of a ticket's line about why it was held.
        UNTRUSTED_LINE (ClassVar[str]): The line that counts the runs that reported untrusted content.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        phase_end (PhaseEnd): The step run after the lines are printed.
        logger (Logger): The logger of the class.

    Notes:
        - **With ``as_json`` nothing is written and no phase end is run.**
        - It logs the phase and counts only.
    """

    NOT_KNOWN: ClassVar[str] = "not known"
    PHASE_LINE: ClassVar[str] = "Phase {phase}: {count} tickets, {done} done."
    TICKET_LINE: ClassVar[str] = (
        "{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s."
    )
    APPROVAL_PART: ClassVar[str] = "approval to first build run {time}"
    HELD_PART: ClassVar[str] = "held by: {reasons}"
    HOST_LINE: ClassVar[str] = "Pull-request figures: not known, no Git host adapter."
    UNTRUSTED_LINE: ClassVar[str] = "Runs that reported untrusted content asking for an action: {count}."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        reader: Optional[PhaseFactsReader] = None,
        phase_end: Optional[PhaseEnd] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the collection.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            reader (Optional[PhaseFactsReader]): The facts reader, a new one when ``None``.
            phase_end (Optional[PhaseEnd]): The phase-end step, a new one on the same console when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else PhaseFactsReader(root)
        self.phase_end = phase_end if phase_end else PhaseEnd(root, self.console, self.reader)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _figure(self, value: Optional[int]) -> str:
        """Write a figure that may not be known.

        Args:
            value (Optional[int]): The figure.

        Returns:
            str: The figure, or ``NOT_KNOWN`` when ``None``.
        """
        return self.NOT_KNOWN if value is None else str(value)

    def _queue(self, ticket: TicketFacts) -> str:
        """Write the parts of a ticket's line about its wait for the first build run.

        Args:
            ticket (TicketFacts): The facts of the ticket.

        Returns:
            str: The wait, then the reasons it was held when there is any, separated by commas.
        """
        waited = ticket.approval_to_start_s
        parts = [self.APPROVAL_PART.format(time=self.NOT_KNOWN if waited is None else f"{waited} s")]
        if ticket.held_reasons:
            parts.append(self.HELD_PART.format(reasons="; ".join(ticket.held_reasons)))
        self.logger.debug("Wrote %d queue parts of %s.", len(parts), ticket.ticket)
        return ", ".join(parts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_line(self, ticket: TicketFacts) -> str:
        """Write the line of one ticket.

        Args:
            ticket (TicketFacts): The facts of the ticket.

        Returns:
            str: The line, with no unit after an agent time that is not known.
        """
        tokens = None
        if ticket.tokens is not None:
            tokens = sum(entry.count for group in ticket.tokens for entry in group.counts)
        line = self.TICKET_LINE.format(
            ticket=ticket.ticket,
            calls=ticket.calls,
            time=self._figure(ticket.agent_time_s),
            tokens=self._figure(tokens),
            events=len(ticket.events),
            pull=self._figure(ticket.pull_request_open_s),
        )
        if ticket.agent_time_s is None:
            self.logger.debug("The agent time of %s is not known.", ticket.ticket)
            line = line.replace(f"agent time {self.NOT_KNOWN} s,", f"agent time {self.NOT_KNOWN},")
        return f"{line.removesuffix('.')}, {self._queue(ticket)}."

    def lines(self, facts: PhaseFacts) -> List[str]:
        """Write the facts as plain lines.

        Args:
            facts (PhaseFacts): The facts of the phase.

        Returns:
            List[str]: The phase line, one line per ticket in order, the total of the runs that reported untrusted
            content, then the host line when no host is available.
        """
        done = sum(1 for ticket in facts.tickets if ticket.done)
        result = [self.PHASE_LINE.format(phase=facts.phase, count=len(facts.tickets), done=done)]
        result.extend(self.ticket_line(ticket) for ticket in facts.tickets)
        untrusted = sum(ticket.untrusted_runs for ticket in facts.tickets)
        result.append(self.UNTRUSTED_LINE.format(count=untrusted))
        if not facts.host_available:
            result.append(self.HOST_LINE)
        self.logger.debug("Wrote %d lines for %s.", len(result), facts.phase)
        return result

    def document(self, facts: PhaseFacts) -> str:
        """Write the facts as JSON.

        Args:
            facts (PhaseFacts): The facts of the phase.

        Returns:
            str: The JSON document, indented by two spaces.
        """
        return facts.model_dump_json(indent=2)

    async def collect(self, phase: str, as_json: bool) -> ExitCode:
        """Collect the facts of a phase, print them, and end the phase unless JSON is asked.

        Args:
            phase (str): The phase, as ``P5``.
            as_json (bool): Whether to print the JSON document only.

        Returns:
            ExitCode: ``SUCCESS`` with ``as_json``, else the code of the phase end.

        Raises:
            SEEfficiencyPhaseInvalidError: If the text is not a phase.
            SEEfficiencyPhaseUnknownError: If the roadmap holds no ticket of the phase.
        """
        facts = await self.reader.read(phase)
        if as_json:
            self.console.write(self.document(facts))
            self.logger.info("Printed the facts of %s as JSON.", facts.phase)
            return ExitCode.SUCCESS
        for line in self.lines(facts):
            self.console.write(line)
        self.logger.info("Printed the facts of %d tickets of %s.", len(facts.tickets), facts.phase)
        return await self.phase_end.end_phase(facts.phase)
