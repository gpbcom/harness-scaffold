from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.collect.collect import EfficiencyCollection
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.epic.writing.writing import EpicReportWriting
from hscaffold.module.rule.flow import RulesFlow


class EpicEfficiencyCollection(RulesFlow):
    """The collection of the facts of an epic, printed as lines or as JSON, then the writing of its report.

    Attributes:
        EPIC_LINE (ClassVar[str]): The first line, about the epic.
        reader (EpicFactsReader): The reader of the facts of an epic.
        collection (EfficiencyCollection): The phase collection, whose ticket and host lines are reused.
        writing (EpicReportWriting): The writing of the report, run after the lines are printed.
        logger (Logger): The logger of the class.

    Notes:
        - **With ``as_json`` nothing is written.**
        - No phase end is run and no graph is drawn, as graphs are drawn only when a phase ends (D57).
        - It logs the epic and counts only.
    """

    EPIC_LINE: ClassVar[str] = "Epic {epic}: {count} tickets, {done} done."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        reader: Optional[EpicFactsReader] = None,
        collection: Optional[EfficiencyCollection] = None,
        writing: Optional[EpicReportWriting] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the collection.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            reader (Optional[EpicFactsReader]): The facts reader, a new one when ``None``.
            collection (Optional[EfficiencyCollection]): The phase collection, a new one on the same console and
                reader when ``None``.
            writing (Optional[EpicReportWriting]): The report writing, a new one on the same console and reader
                when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else EpicFactsReader(root)
        self.collection = collection if collection else EfficiencyCollection(root, self.console, self.reader)
        self.writing = writing if writing else EpicReportWriting(root, self.console, reader=self.reader)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, facts: EpicFacts) -> List[str]:
        """Write the facts as plain lines.

        Args:
            facts (EpicFacts): The facts of the epic.

        Returns:
            List[str]: The epic line, one line per ticket in order, then the host line when no host is available.
        """
        done = sum(1 for ticket in facts.tickets if ticket.done)
        result = [self.EPIC_LINE.format(epic=facts.epic, count=len(facts.tickets), done=done)]
        result.extend(self.collection.ticket_line(ticket) for ticket in facts.tickets)
        if not facts.host_available:
            result.append(EfficiencyCollection.HOST_LINE)
        self.logger.debug("Wrote %d lines for %s.", len(result), facts.epic)
        return result

    def document(self, facts: EpicFacts) -> str:
        """Write the facts as JSON.

        Args:
            facts (EpicFacts): The facts of the epic.

        Returns:
            str: The JSON document, indented by two spaces.
        """
        return facts.model_dump_json(indent=2)

    async def collect(self, epic: str, as_json: bool) -> ExitCode:
        """Collect the facts of an epic, print them, and have its report written unless JSON is asked.

        Args:
            epic (str): The epic, as ``E5.2``.
            as_json (bool): Whether to print the JSON document only.

        Returns:
            ExitCode: ``SUCCESS`` with ``as_json``, else the code of the writing of the report.

        Raises:
            SEEfficiencyEpicInvalidError: If the text is not an epic.
            SEEfficiencyEpicUnknownError: If the roadmap holds no ticket of the epic.
        """
        facts = await self.reader.read_epic(epic)
        if as_json:
            self.console.write(self.document(facts))
            self.logger.info("Printed the facts of %s as JSON.", facts.epic)
            return ExitCode.SUCCESS
        for line in self.lines(facts):
            self.console.write(line)
        self.logger.info("Printed the facts of %d tickets of %s.", len(facts.tickets), facts.epic)
        return await self.writing.write(facts.epic)
