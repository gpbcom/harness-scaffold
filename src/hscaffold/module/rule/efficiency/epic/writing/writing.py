from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.module.rule.efficiency.enums import LeverPriority
from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.epic.check.check import EpicReportCheck
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.exception import SEEfficiencyEpicNotDoneError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from hscaffold.module.rule.flow import RulesFlow


class EpicReportWriting(RulesFlow):
    """The flow in which the efficiency analyst writes the report of a done epic (UC-F7-10).

    Attributes:
        reader (EpicFactsReader): The reader of the facts of an epic.
        report (EfficiencyReportFile): The report files.
        checker (EpicReportCheck): The check of a report against the facts.
        writing (EfficiencyReportWriting): The phase flow, whose template and analyst run are reused.
        logger (Logger): The logger of the flow.

    Notes:
        - **A report is kept only when its check passes**, and nothing is written when the analyst fails.
        - **No prompt, answer or report text is logged**, only the epic, paths and counts.
    """

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        reader: Optional[EpicFactsReader] = None,
        report: Optional[EfficiencyReportFile] = None,
        checker: Optional[EpicReportCheck] = None,
        writing: Optional[EfficiencyReportWriting] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter of the analyst, the first configured tool when ``None``.
            reader (Optional[EpicFactsReader]): The facts reader, a new one when ``None``.
            report (Optional[EfficiencyReportFile]): The report files, new ones when ``None``.
            checker (Optional[EpicReportCheck]): The report check, a new one when ``None``.
            writing (Optional[EfficiencyReportWriting]): The phase flow to reuse, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.reader = reader if reader else EpicFactsReader(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.checker = checker if checker else EpicReportCheck(root, self.console, self.reader, self.report)
        self.writing = (
            writing if writing else EfficiencyReportWriting(root, self.console, adapter, self.reader, self.report)
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def phase_before(self, epic: str) -> Optional[str]:
        """Give the phase before the one of an epic.

        Args:
            epic (str): The epic, such as ``E3.2``.

        Returns:
            Optional[str]: The phase before, such as ``P2``, ``None`` for an epic of phase 0.
        """
        number = int(epic[1:].split(".")[0])
        if number < 1:
            self.logger.debug("%s has no phase before.", epic)
            return None
        return f"P{number - 1}"

    def prompt(self, facts: EpicFacts, previous: Optional[str], phase_report: Optional[str], template: str) -> str:
        """Build the prompt of the analyst.

        Args:
            facts (EpicFacts): The facts of the epic.
            previous (Optional[str]): The report of the previous epic, ``None`` when there is none.
            phase_report (Optional[str]): The report of the phase before, ``None`` when there is none.
            template (str): The report template.

        Returns:
            str: The prompt.
        """
        priorities = ", ".join(priority.value for priority in LeverPriority)
        parts: List[str] = [
            f"Write the efficiency report of the epic {facts.epic} from this template, "
            "and answer with the report only.",
            template.replace("{phase}", facts.epic),
            "The facts of the epic, as JSON:",
            facts.model_dump_json(indent=2),
        ]
        if previous is not None:
            parts += [
                "The report of the previous epic:",
                previous,
                "Say what each lever of the previous epic changed, and cite its ID.",
            ]
        if phase_report is not None:
            parts += ["The report of the phase before:", phase_report]
        parts.append(
            "Write only figures found in the facts, and write not known for the rest. "
            f"Give each lever an ID LV-{facts.epic}-<nn>, with two digits, "
            f"and a priority among {priorities}."
        )
        self.logger.debug("Built the prompt of %s from %d parts.", facts.epic, len(parts))
        return "\n\n".join(parts)

    async def write(self, epic: str) -> ExitCode:
        """Write the efficiency report of a done epic, and keep it only when its check passes.

        Args:
            epic (str): The epic, such as ``E3.2``.

        Returns:
            ExitCode: ``SUCCESS`` when the report is kept, else ``FAILURE``.

        Raises:
            SEEfficiencyEpicInvalidError: When the epic ID is not valid.
            SEEfficiencyEpicUnknownError: When the roadmap has no such epic.
            SEEfficiencyEpicNotDoneError: When a ticket of the epic is not done.
            SEEfficiencyAnalystFailedError: When the analyst fails or gives no report.
        """
        facts = await self.reader.read_epic(epic)
        pending = [ticket.ticket for ticket in facts.tickets if not ticket.done]
        if pending:
            self.logger.error("%s has %d tickets not done.", facts.epic, len(pending))
            raise SEEfficiencyEpicNotDoneError(
                f"{facts.epic} has tickets not done: {', '.join(pending)}.",
                "Write the report once every ticket of the epic is done.",
            )
        before = self.reader.previous(facts.epic)
        previous = self.report.read(before) if before is not None and self.report.exists(before) else None
        phase = self.phase_before(facts.epic)
        phase_report = self.report.read(phase) if phase is not None and self.report.exists(phase) else None
        text = await self.writing.analyse(self.prompt(facts, previous, phase_report, self.writing.template()))
        found = self.checker.findings(text, facts, previous)
        if found:
            for item in found:
                where = EfficiencyReportFile.HEADINGS[item.section] if item.section is not None else "Report"
                self.console.text(f"{where} line {item.line}: {item.message}")
            self.logger.warning("The report of %s has %d findings, not written.", facts.epic, len(found))
            return ExitCode.FAILURE
        path = self.report.write(facts.epic, text)
        self.console.text(f"The efficiency report of {facts.epic} is written: {path}")
        self.logger.info("Wrote the report of %s.", facts.epic)
        return ExitCode.SUCCESS
