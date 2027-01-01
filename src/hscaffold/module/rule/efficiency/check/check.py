from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern, compile
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection, LeverPriority
from hscaffold.model.module.rule.efficiency.finding.finding import EfficiencyFinding
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.flow import RulesFlow


class EfficiencyReportCheck(RulesFlow):
    """The check of the efficiency report of a phase against the facts collected for it.

    Attributes:
        LEVER_ID (ClassVar[str]): The pattern of a lever ID, with the number of its phase.
        PLACEHOLDERS (ClassVar[Tuple[str, ...]]): The strings that mark text left to write.
        NOT_KNOWN (ClassVar[str]): The words a report writes for a figure it does not have.
        MERMAID (ClassVar[str]): The start of a Mermaid chart.
        STRIPPED (ClassVar[Tuple[Pattern[str], ...]]): What is removed from a line before its figures are read, in
            order: code spans, link targets, dates, times, epic lever IDs, hyphenated IDs and IDs.
        FIGURE (ClassVar[Pattern[str]]): A figure, with its thousands commas and its decimals.
        LEVER (ClassVar[Pattern[str]]): The compiled ``LEVER_ID``.
        SEPARATOR (ClassVar[Pattern[str]]): A separator row of a table.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        report (EfficiencyReportFile): The report files.
        heading (DocumentHeading): The comparison of headings.
        logger (Logger): The logger of the class.

    Notes:
        - **No report text is logged**, only counts, sections and lines.
        - The same text gives the same findings on every operating system: line ends are normalised and the
          findings are sorted.
    """

    LEVER_ID: ClassVar[str] = r"^LV-P(\d+)-(\d{2})$"
    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("TODO", "TBD", "FIXME", "{{", "}}")
    NOT_KNOWN: ClassVar[str] = "not known"
    MERMAID: ClassVar[str] = "```mermaid"
    STRIPPED: ClassVar[Tuple[Pattern[str], ...]] = (
        compile(r"`[^`]*`"),
        compile(r"\]\([^)]*\)"),
        compile(r"\d{4}-\d{2}-\d{2}"),
        compile(r"\d{1,2}:\d{2}(?::\d{2})?"),
        compile(r"\bLV-E\d+\.\d+-\d{2}\b"),
        compile(r"\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b"),
        compile(r"\b[A-Z]+\d+(?:\.\d+)?\b"),
    )
    FIGURE: ClassVar[Pattern[str]] = compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
    LEVER: ClassVar[Pattern[str]] = compile(LEVER_ID)
    SEPARATOR: ClassVar[Pattern[str]] = compile(r"^[|\-: ]+$")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        reader: Optional[PhaseFactsReader] = None,
        report: Optional[EfficiencyReportFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            reader (Optional[PhaseFactsReader]): The facts reader, a new one when ``None``.
            report (Optional[EfficiencyReportFile]): The report files, new ones when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else PhaseFactsReader(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.heading = DocumentHeading()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _section_of(self, line: str) -> Optional[EfficiencySection]:
        """Give the section a line is the heading of.

        Args:
            line (str): The line.

        Returns:
            Optional[EfficiencySection]: The section, or ``None`` when the line is no heading of the report.
        """
        if not line.startswith("## "):
            return None
        for section, text in EfficiencyReportFile.HEADINGS.items():
            if self.heading.same(line, f"## {text}"):
                self.logger.debug("A line is the heading of %s.", section.value)
                return section
        return None

    def _sections(self, lines: List[str]) -> List[Optional[EfficiencySection]]:
        """Give the section of each line: the last heading at or above it.

        Args:
            lines (List[str]): The lines of the report.

        Returns:
            List[Optional[EfficiencySection]]: One section per line, ``None`` before the first heading.
        """
        current: Optional[EfficiencySection] = None
        sections: List[Optional[EfficiencySection]] = []
        for line in lines:
            current = self._section_of(line) or current
            sections.append(current)
        self.logger.debug("Placed %d lines in sections.", len(sections))
        return sections

    def _add(
        self,
        found: List[EfficiencyFinding],
        section: Optional[EfficiencySection],
        line: int,
        subject: str,
        message: str,
    ) -> None:
        """Add one finding.

        Args:
            found (List[EfficiencyFinding]): The findings so far.
            section (Optional[EfficiencySection]): The section concerned.
            line (int): The 1-based line, 0 for none.
            subject (str): What is named.
            message (str): What is wrong.
        """
        found.append(EfficiencyFinding(section=section, line=line, subject=subject, message=message))

    def _headings(self, lines: List[str], found: List[EfficiencyFinding]) -> None:
        """Find the sections that are missing or out of order.

        Args:
            lines (List[str]): The lines of the report.
            found (List[EfficiencyFinding]): The findings, added to.
        """
        order = list(EfficiencyReportFile.HEADINGS)
        seen: Set[EfficiencySection] = set()
        highest = -1
        for number, line in enumerate(lines, start=1):
            section = self._section_of(line)
            if section is None:
                continue
            seen.add(section)
            text = EfficiencyReportFile.HEADINGS[section]
            if order.index(section) < highest:
                self._add(found, section, number, text, f"The section {text} is out of order.")
            highest = max(highest, order.index(section))
        for section, text in EfficiencyReportFile.HEADINGS.items():
            if section not in seen:
                self._add(found, section, 0, text, f"The section {text} is missing.")
        self.logger.debug("Checked %d lines for sections.", len(lines))

    def _callouts(self, lines: List[str], found: List[EfficiencyFinding]) -> None:
        """Find a missing status callout or Mermaid chart.

        Args:
            lines (List[str]): The lines of the report.
            found (List[EfficiencyFinding]): The findings, added to.
        """
        first = next((index for index, line in enumerate(lines) if line.startswith("## ")), len(lines))
        if not any(line.startswith(">") for line in lines[:first]):
            self._add(found, None, 0, "status", "There is no status callout before the first section.")
        if not any(line.startswith(self.MERMAID) for line in lines):
            self._add(found, None, 0, "mermaid", "There is no Mermaid chart.")
        self.logger.debug("Checked %d lines for the callout and the chart.", len(lines))

    def _cells(self, row: str) -> List[str]:
        """Split a table row into its stripped cells.

        Args:
            row (str): The row, starting with ``|``.

        Returns:
            List[str]: The cells, without the outer bars.
        """
        text = row.strip()
        text = text[1:]
        if text.endswith("|"):
            text = text[:-1]
        cells = [cell.strip() for cell in text.split("|")]
        self.logger.debug("Split a row into %d cells.", len(cells))
        return cells

    def _levers(
        self,
        lines: List[str],
        sections: List[Optional[EfficiencySection]],
        lever: Pattern[str],
        scope: str,
        owner: str,
        found: List[EfficiencyFinding],
    ) -> None:
        """Find the levers whose ID or priority is wrong, or the lack of any lever.

        Args:
            lines (List[str]): The lines of the report.
            sections (List[Optional[EfficiencySection]]): The section of each line.
            lever (Pattern[str]): The pattern of a lever ID, whose first group is the scope.
            scope (str): The value the first group must have.
            owner (str): What the levers belong to, as named in the message.
            found (List[EfficiencyFinding]): The findings, added to.
        """
        priorities = {priority.value for priority in LeverPriority}
        rows = 0
        header_seen = False
        for index, line in enumerate(lines):
            if sections[index] != EfficiencySection.LEVERS or not line.startswith("|"):
                continue
            if not header_seen:
                header_seen = True
                continue
            if self.SEPARATOR.match(line.strip()):
                continue
            rows += 1
            cells = self._cells(line)
            first = cells[0]
            matched = lever.match(first)
            if matched is None or matched.group(1) != scope:
                self._add(found, EfficiencySection.LEVERS, index + 1, first, f"The lever ID {first} is not of {owner}.")
            if cells[-1] not in priorities:
                self._add(found, EfficiencySection.LEVERS, index + 1, first, f"The lever {first} has no priority.")
        if rows == 0:
            self._add(found, EfficiencySection.LEVERS, 0, "levers", "The levers table has no lever.")
        self.logger.debug("Checked %d lever rows.", rows)

    def _placeholders(
        self, lines: List[str], sections: List[Optional[EfficiencySection]], found: List[EfficiencyFinding]
    ) -> None:
        """Find the placeholders left in the text.

        Args:
            lines (List[str]): The lines of the report.
            sections (List[Optional[EfficiencySection]]): The section of each line.
            found (List[EfficiencyFinding]): The findings, added to.
        """
        for index, line in enumerate(lines):
            for placeholder in self.PLACEHOLDERS:
                if placeholder in line:
                    self._add(
                        found, sections[index], index + 1, placeholder, f"The text holds the placeholder {placeholder}."
                    )
        self.logger.debug("Checked %d lines for placeholders.", len(lines))

    def _unknown_figures(
        self,
        lines: List[str],
        sections: List[Optional[EfficiencySection]],
        known: Set[str],
        found: List[EfficiencyFinding],
    ) -> None:
        """Find the figures that are not in the collected facts.

        Args:
            lines (List[str]): The lines of the report.
            sections (List[Optional[EfficiencySection]]): The section of each line.
            known (Set[str]): The figures of the facts.
            found (List[EfficiencyFinding]): The findings, added to.
        """
        for index, line in enumerate(lines):
            text = line
            for pattern in self.STRIPPED:
                text = pattern.sub(" ", text)
            for matched in self.FIGURE.finditer(text):
                written = matched.group(0)
                if written.replace(",", "") not in known:
                    self._add(
                        found,
                        sections[index],
                        index + 1,
                        written,
                        f"The figure {written} is not in the collected facts.",
                    )
        self.logger.debug("Checked the figures of %d lines.", len(lines))

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_figures(self, tickets: List[TicketFacts]) -> Set[str]:
        """Give the figures of a list of tickets that a report may state.

        Args:
            tickets (List[TicketFacts]): The facts of the tickets.

        Returns:
            Set[str]: The decimal text of each figure, with no separator.
        """
        numbers: Set[int] = {len(tickets), sum(1 for ticket in tickets if ticket.done)}
        calls = [ticket.calls for ticket in tickets]
        events = [len(ticket.events) for ticket in tickets]
        numbers.update(calls)
        numbers.add(sum(calls))
        numbers.update(events)
        numbers.add(sum(events))
        times = [ticket.agent_time_s for ticket in tickets if ticket.agent_time_s is not None]
        for seconds in [*times, sum(times)]:
            numbers.update((seconds, seconds // 60, seconds // 3600))
        per_model: Dict[str, int] = {}
        per_agent: Dict[str, int] = {}
        overall = 0
        for ticket in tickets:
            if ticket.tokens is None:
                continue
            total = 0
            for group in ticket.tokens:
                for entry in group.counts:
                    numbers.add(entry.count)
                    total += entry.count
                    per_model[entry.key] = per_model.get(entry.key, 0) + entry.count
                    per_agent[group.key] = per_agent.get(group.key, 0) + entry.count
            numbers.add(total)
            overall += total
        numbers.update(per_model.values())
        numbers.update(per_agent.values())
        numbers.add(overall)
        for ticket in tickets:
            if ticket.pull_request_open_s is not None:
                numbers.update((ticket.pull_request_open_s, ticket.pull_request_open_s // 60))
        known = {str(number) for number in numbers}
        self.logger.debug("Gathered %d figures from %d tickets.", len(known), len(tickets))
        return known

    def figures(self, facts: PhaseFacts) -> Set[str]:
        """Give the figures of the facts that a report may state.

        Args:
            facts (PhaseFacts): The facts of the phase.

        Returns:
            Set[str]: The decimal text of each figure, with no separator.
        """
        return self.ticket_figures(facts.tickets)

    def report_findings(
        self, text: str, tickets: List[TicketFacts], lever: Pattern[str], scope: str, owner: str
    ) -> List[EfficiencyFinding]:
        """Check a report against the facts of its tickets.

        Args:
            text (str): The report.
            tickets (List[TicketFacts]): The facts of the tickets the report covers.
            lever (Pattern[str]): The pattern of a lever ID, whose first group is the scope.
            scope (str): The value the first group of a lever ID must have.
            owner (str): What the report is of, as named in the message of a wrong lever ID.

        Returns:
            List[EfficiencyFinding]: The findings, sorted by line then subject.
        """
        lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        sections = self._sections(lines)
        found: List[EfficiencyFinding] = []
        self._headings(lines, found)
        self._callouts(lines, found)
        self._levers(lines, sections, lever, scope, owner, found)
        self._placeholders(lines, sections, found)
        self._unknown_figures(lines, sections, self.ticket_figures(tickets), found)
        found.sort(key=lambda item: (item.line, item.subject))
        self.logger.info("Found %d findings in %d lines.", len(found), len(lines))
        return found

    def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]:
        """Check a report against the facts.

        Args:
            text (str): The report.
            facts (PhaseFacts): The facts of the phase.

        Returns:
            List[EfficiencyFinding]: The findings, sorted by line then subject.
        """
        return self.report_findings(text, facts.tickets, self.LEVER, facts.phase[1:], facts.phase)

    async def check(self, phase: str) -> ExitCode:
        """Check the efficiency report of a phase and print the result.

        Args:
            phase (str): The phase, such as ``P3``.

        Returns:
            ExitCode: ``SUCCESS`` when the report is valid, else ``FAILURE``.

        Raises:
            SEEfficiencyReportMissingError: If the report does not exist.
            SEEfficiencyPhaseInvalidError: If the phase is not written as ``P`` and a number.
            SEEfficiencyPhaseUnknownError: If the roadmap holds no ticket of the phase.
        """
        facts = await self.reader.read(phase)
        text = self.report.read(facts.phase)
        found = self.findings(text, facts)
        for item in found:
            where = EfficiencyReportFile.HEADINGS[item.section] if item.section is not None else "Report"
            self.console.text(f"{where} line {item.line}: {item.message}")
        if found:
            self.logger.info("The report of %s has %d findings.", facts.phase, len(found))
            return ExitCode.FAILURE
        self.console.text(f"The efficiency report of {facts.phase} is valid.")
        self.logger.info("The report of %s is valid.", facts.phase)
        return ExitCode.SUCCESS
