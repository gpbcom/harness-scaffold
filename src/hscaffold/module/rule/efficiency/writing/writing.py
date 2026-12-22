from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.model.module.rule.efficiency.enums import LeverPriority
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.exception import SEEfficiencyAnalystFailedError, SEEfficiencyPhaseNotDoneError
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.ticket.agent.agent import TicketAgent


class EfficiencyReportWriting(RulesFlow):
    """The flow that has the efficiency analyst write the report of a done phase (UC-F7-06).

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time the analyst has, in seconds.
        TASK_ID (ClassVar[str]): The task ID of the analyst's run.
        TEMPLATE (ClassVar[str]): The report template, relative to ``conf/templates/``.
        adapter (Optional[AiToolAdapter]): The adapter of the analyst, the project's AI tool when ``None``.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        report (EfficiencyReportFile): The report files.
        checker (EfficiencyReportCheck): The check of a report against the facts.
        logger (Logger): The logger of the flow.

    Notes:
        - **A report is kept only when its check passes**, and no figure is invented.
        - **No prompt, answer or report text is logged**, only the phase, paths and counts.
    """

    TIMEOUT_S: ClassVar[int] = 3600
    TASK_ID: ClassVar[str] = "efficiency"
    TEMPLATE: ClassVar[str] = "rule/efficiency-report.md"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        reader: Optional[PhaseFactsReader] = None,
        report: Optional[EfficiencyReportFile] = None,
        checker: Optional[EfficiencyReportCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter of the analyst, the first configured tool when ``None``.
            reader (Optional[PhaseFactsReader]): The facts reader, a new one when ``None``.
            report (Optional[EfficiencyReportFile]): The report files, new ones when ``None``.
            checker (Optional[EfficiencyReportCheck]): The report check, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.reader = reader if reader else PhaseFactsReader(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.checker = checker if checker else EfficiencyReportCheck(root, self.console, self.reader, self.report)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapter(self) -> AiToolAdapter:
        """Give the adapter that runs the analyst.

        Returns:
            AiToolAdapter: The adapter given, else the one of the first tool of ``harness.yaml``.
        """
        if self.adapter is not None:
            return self.adapter
        self.logger.debug("No adapter given, using the project's AI tool.")
        return TicketAgent(self.root).adapter_for(self.harness())

    def _previous(self, phase: str) -> Optional[str]:
        """Read the report of the phase before, when there is one.

        Args:
            phase (str): The phase, such as ``P3``.

        Returns:
            Optional[str]: The text of the previous report, ``None`` when there is none.
        """
        number = int(phase[1:])
        if number < 1:
            self.logger.debug("%s has no previous phase.", phase)
            return None
        before = f"P{number - 1}"
        if not self.report.exists(before):
            self.logger.debug("There is no report for %s.", before)
            return None
        return self.report.read(before)

    async def _analyst(self, prompt: str) -> str:
        """Run the analyst once and give its text.

        Args:
            prompt (str): The prompt of the analyst.

        Returns:
            str: The text of its answer.

        Raises:
            SEEfficiencyAnalystFailedError: When the run fails, is not done or gives no text.
        """
        request = AgentRunRequestBuilder().build(
            self.TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(self.root), self.TIMEOUT_S
        )
        run = AgentRunFactory(self._adapter(), request).create()
        self.root.mkdir(parents=True, exist_ok=True)
        try:
            await run.execute()
        except SEAgentRunError as error:
            self.logger.error("The analyst could not run: %s.", type(error).__name__)
            raise SEEfficiencyAnalystFailedError(
                f"The efficiency analyst could not run: {error}",
                "Check the AI tool, then write the report again.",
            ) from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE or not result.output.text.strip():
            status = result.status.value if result is not None else "none"
            self.logger.error("The analyst gave no report, status %s.", status)
            raise SEEfficiencyAnalystFailedError(
                "The efficiency analyst gave no report.",
                "Write the report again.",
            )
        return result.output.text

    ############################
    # Publicly Exposed Methods #
    ############################

    def template(self) -> str:
        """Read the report template.

        Returns:
            str: The template text, with ``{phase}`` left in it.
        """
        path = AppConfigFile().templates().joinpath(*self.TEMPLATE.split("/"))
        self.logger.debug("Reading the template %s.", path)
        return path.read_text(encoding="utf-8")

    def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str:
        """Build the prompt of the analyst.

        Args:
            facts (PhaseFacts): The facts of the phase.
            previous (Optional[str]): The report of the previous phase, ``None`` when there is none.
            template (str): The report template.

        Returns:
            str: The prompt.
        """
        priorities = ", ".join(priority.value for priority in LeverPriority)
        parts = [
            f"Write the efficiency report of {facts.phase} from this template, and answer with the report only.",
            template.replace("{phase}", facts.phase),
            "The facts of the phase, as JSON:",
            facts.model_dump_json(indent=2),
        ]
        if previous is not None:
            parts += ["The report of the previous phase:", previous]
        parts.append(
            "Write only figures found in the facts, and write not known for the rest. "
            f"Give each lever an ID LV-{facts.phase}-<nn>, with two digits, "
            f"and a priority among {priorities}."
        )
        self.logger.debug("Built the prompt of %s from %d parts.", facts.phase, len(parts))
        return "\n\n".join(parts)

    async def write(self, phase: str) -> ExitCode:
        """Write the efficiency report of a done phase, and keep it only when its check passes.

        Args:
            phase (str): The phase, such as ``P3``.

        Returns:
            ExitCode: ``SUCCESS`` when the report is kept, else ``FAILURE``.

        Raises:
            SEEfficiencyPhaseNotDoneError: When a ticket of the phase is not done.
            SEEfficiencyAnalystFailedError: When the analyst fails or gives no report.
        """
        facts = await self.reader.read(phase)
        pending = [ticket.ticket for ticket in facts.tickets if not ticket.done]
        if pending:
            self.logger.error("%s has %d tickets not done.", facts.phase, len(pending))
            raise SEEfficiencyPhaseNotDoneError(
                f"{facts.phase} has tickets not done: {', '.join(pending)}.",
                "Write the report once every ticket of the phase is done.",
            )
        previous = self._previous(facts.phase)
        text = await self._analyst(self.prompt(facts, previous, self.template()))
        found = self.checker.findings(text, facts)
        if found:
            for item in found:
                where = EfficiencyReportFile.HEADINGS[item.section] if item.section is not None else "Report"
                self.console.text(f"{where} line {item.line}: {item.message}")
            self.logger.warning("The report of %s has %d findings, not written.", facts.phase, len(found))
            return ExitCode.FAILURE
        path = self.report.write(facts.phase, text)
        self.console.text(f"The efficiency report of {facts.phase} is written: {path}")
        self.logger.info("Wrote the report of %s.", facts.phase)
        return ExitCode.SUCCESS
