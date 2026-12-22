from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern, compile
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.model.module.rule.efficiency.finding.finding import EfficiencyFinding
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.flow import RulesFlow


class EpicReportCheck(RulesFlow):
    """The check of the efficiency report of an epic against the facts collected for it.

    Attributes:
        LEVER_ID (ClassVar[str]): The pattern of a lever ID of an epic, with the number of its epic.
        LEVER (ClassVar[Pattern[str]]): The compiled ``LEVER_ID``.
        CITED (ClassVar[Pattern[str]]): A lever ID of an epic, found anywhere in a text.
        reader (EpicFactsReader): The reader of the facts of an epic.
        report (EfficiencyReportFile): The report files.
        checker (EfficiencyReportCheck): The check of a report, shared with the phase report.
        logger (Logger): The logger of the class.

    Notes:
        - **No report text is logged**, only counts, sections and lines.
    """

    LEVER_ID: ClassVar[str] = r"^LV-E(\d+\.\d+)-(\d{2})$"
    LEVER: ClassVar[Pattern[str]] = compile(LEVER_ID)
    CITED: ClassVar[Pattern[str]] = compile(r"\bLV-E\d+\.\d+-\d{2}\b")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        reader: Optional[EpicFactsReader] = None,
        report: Optional[EfficiencyReportFile] = None,
        checker: Optional[EfficiencyReportCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            reader (Optional[EpicFactsReader]): The facts reader, a new one when ``None``.
            report (Optional[EfficiencyReportFile]): The report files, new ones when ``None``.
            checker (Optional[EfficiencyReportCheck]): The report check, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else EpicFactsReader(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.checker = checker if checker else EfficiencyReportCheck(root, self.console, self.reader, self.report)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lever_ids(self, text: str) -> List[str]:
        """Give the lever IDs that open a table row.

        Args:
            text (str): The report.

        Returns:
            List[str]: The IDs, in order, each once.
        """
        ids: List[str] = []
        for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
            if not line.startswith("|"):
                continue
            cell = line.strip("|").split("|")[0].strip()
            if self.LEVER.match(cell) and cell not in ids:
                ids.append(cell)
        self.logger.debug("Found %d lever IDs.", len(ids))
        return ids

    def findings(self, text: str, facts: EpicFacts, previous: Optional[str]) -> List[EfficiencyFinding]:
        """Check a report against the facts and the report of the previous epic.

        Args:
            text (str): The report.
            facts (EpicFacts): The facts of the epic.
            previous (Optional[str]): The report of the previous epic, ``None`` when there is none.

        Returns:
            List[EfficiencyFinding]: The findings, sorted by line then subject.
        """
        found = self.checker.report_findings(text, facts.tickets, self.LEVER, facts.epic[1:], facts.epic)
        if previous is not None:
            cited = self.CITED.findall(text)
            for lever in self.lever_ids(previous):
                if lever not in cited:
                    message = f"The lever {lever} of the previous epic is not followed up."
                    found.append(
                        EfficiencyFinding(section=EfficiencySection.LEVERS, line=0, subject=lever, message=message)
                    )
        found.sort(key=lambda item: (item.line, item.subject))
        self.logger.info("Found %d findings.", len(found))
        return found

    async def check(self, epic: str) -> ExitCode:
        """Check the efficiency report of an epic and print the result.

        Args:
            epic (str): The epic, such as ``E3.1``.

        Returns:
            ExitCode: ``SUCCESS`` when the report is valid, else ``FAILURE``.

        Raises:
            SEEfficiencyReportMissingError: If the report does not exist.
            SEEfficiencyEpicInvalidError: If the epic is not written as ``E``, a number, a dot and a number.
            SEEfficiencyEpicUnknownError: If the roadmap holds no ticket of the epic.
        """
        facts = await self.reader.read_epic(epic)
        text = self.report.read(facts.epic)
        earlier = self.reader.previous(facts.epic)
        previous = self.report.read(earlier) if earlier is not None and self.report.exists(earlier) else None
        found = self.findings(text, facts, previous)
        for item in found:
            where = EfficiencyReportFile.HEADINGS[item.section] if item.section is not None else "Report"
            self.console.text(f"{where} line {item.line}: {item.message}")
        if found:
            self.logger.info("The report of %s has %d findings.", facts.epic, len(found))
            return ExitCode.FAILURE
        self.console.text(f"The efficiency report of {facts.epic} is valid.")
        self.logger.info("The report of %s is valid.", facts.epic)
        return ExitCode.SUCCESS
