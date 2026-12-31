from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, cast

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused, SEScratchError
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.rule.efficiency.analyst.analyst import EfficiencyAnalystAnswer
from hscaffold.model.module.rule.efficiency.enums import LeverPriority
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.check.check import EfficiencyReportCheck
from hscaffold.module.rule.efficiency.exception import SEEfficiencyAnalystFailedError, SEEfficiencyPhaseNotDoneError
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketToolMissing


class EfficiencyReportWriting(RulesFlow):
    """The flow that has the efficiency analyst write the report of a done phase (UC-F7-06).

    Attributes:
        TASK_ID (ClassVar[str]): The task ID of the analyst's call.
        TEMPLATE (ClassVar[str]): The report template, relative to ``conf/templates/``.
        ANSWER_LINE (ClassVar[str]): The last part of every brief, which asks for the answer as one JSON object.
        adapter (Optional[AiToolAdapter]): The adapter of the analyst, the project's AI tool when ``None``.
        reader (PhaseFactsReader): The reader of the facts of a phase.
        report (EfficiencyReportFile): The report files.
        checker (EfficiencyReportCheck): The check of a report against the facts.
        journal (Optional[CallJournal]): The journal of the call, the call's default when ``None``.
        throttle (Optional[MachineThrottle]): The throttle of the call, the call's default when ``None``.
        credit (Optional[CreditCheck]): The credit check of the call, the call's default when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - **A report is kept only when its check passes**, and no figure is invented.
        - **No prompt, answer or report text is logged**, only the phase, paths and counts.
    """

    TASK_ID: ClassVar[str] = "efficiency"
    TEMPLATE: ClassVar[str] = "rule/efficiency-report.md"
    ANSWER_LINE: ClassVar[str] = (
        "Answer with one JSON object and nothing else, whose only key `report` holds the whole report."
    )

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        reader: Optional[PhaseFactsReader] = None,
        report: Optional[EfficiencyReportFile] = None,
        checker: Optional[EfficiencyReportCheck] = None,
        journal: Optional[CallJournal] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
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
            journal (Optional[CallJournal]): The journal of the call, the call's default when ``None``.
            throttle (Optional[MachineThrottle]): The throttle of the call, the call's default when ``None``.
            credit (Optional[CreditCheck]): The credit check of the call, the call's default when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.reader = reader if reader else PhaseFactsReader(root)
        self.report = report if report else EfficiencyReportFile(root)
        self.checker = checker if checker else EfficiencyReportCheck(root, self.console, self.reader, self.report)
        self.journal = journal
        self.throttle = throttle
        self.credit = credit
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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

    def _could_not_run(self, failure: SEEfficiencyAnalystFailedError) -> SEEfficiencyAnalystFailedError:
        """Build the error of an analyst that could not run, quoting what stopped it.

        Args:
            failure (SEEfficiencyAnalystFailedError): The mapped error, whose cause is the error of the call.

        Returns:
            SEEfficiencyAnalystFailedError: The error, ready to be raised.
        """
        self.logger.debug("Quoting the error that stopped the analyst.")
        return SEEfficiencyAnalystFailedError(
            f"The efficiency analyst could not run: {failure.__cause__}",
            failure.action,
        )

    async def _call(self, config: HarnessConfig, brief: str) -> str:
        """Execute the one call of the analyst.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            brief (str): The instruction given to the analyst.

        Returns:
            str: The report of its validated answer.
        """
        call = OneShotAgentFactory(
            AgentKind.EFFICIENCY_ANALYST,
            self.TASK_ID,
            brief,
            EfficiencyAnalystAnswer,
            config,
            self.root,
            routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST),
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the efficiency analyst.")
        await call.execute()
        self.logger.info("The efficiency analyst answered.")
        return cast(EfficiencyAnalystAnswer, call.answer).report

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
            f"Write the efficiency report of {facts.phase} from this template.",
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

    async def analyse(self, prompt: str) -> str:
        """Ask the analyst once and give its report.

        Args:
            prompt (str): The prompt of the analyst, which ``ANSWER_LINE`` follows in the brief.

        Returns:
            str: The report of its answer.

        Raises:
            SEEfficiencyAnalystFailedError: When the analyst cannot run or gives no report.
            SETicketToolMissing: When the configuration lists no AI tool.
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
        """
        config = self.harness()
        answer_guard = AsyncCallGuard(
            SEEfficiencyAnalystFailedError,
            cause="The efficiency analyst gave no report.",
            action="Write the report again.",
            mapped=(SEAgentNotDone, SEAgentAnswerInvalid, SEAgentWriteRefused),
        )
        run_guard = AsyncCallGuard(
            SEEfficiencyAnalystFailedError,
            action="Check the AI tool, then write the report again.",
            mapped=(SEAgentRunError, SEScratchError),
        )
        tool_guard = AsyncCallGuard(
            SETicketToolMissing,
            cause="The configuration lists no AI tool.",
            action="Add an AI tool to ai-tools in harness.yaml.",
            mapped=(SERoutingToolMissingError,),
        )
        try:
            return await tool_guard(run_guard(answer_guard(self._call)))(config, f"{prompt}\n\n{self.ANSWER_LINE}")
        except SEEfficiencyAnalystFailedError as error:
            if isinstance(error.__cause__, (SEAgentNotDone, SEAgentAnswerInvalid, SEAgentWriteRefused)):
                self.logger.error("The analyst gave no report: %s.", type(error.__cause__).__name__)
                raise
            self.logger.error("The analyst could not run: %s.", type(error.__cause__).__name__)
            raise self._could_not_run(error) from error.__cause__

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
        text = await self.analyse(self.prompt(facts, previous, self.template()))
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
