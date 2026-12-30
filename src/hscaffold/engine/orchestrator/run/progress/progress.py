from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from time import monotonic
from typing import Callable, ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.reach.reach import TicketReachBuilder
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressError
from hscaffold.engine.orchestrator.run.progress.source.source import ProgressSource
from hscaffold.engine.orchestrator.run.progress.state.state import AgentStateJudge
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile


class ProgressReporter:
    """Build the progress report of a run from its journal and the machine, and print one per interval.

    Attributes:
        REACH_SKILL (str): The command skill a report's reach tells the person to call.
        source (ProgressSource): What the report reads of the journal.
        meter (MachineMeter): What the report reads of the machine.
        printer (ProgressReportPrinter): Prints each report.
        config (OrchestratorConfig): The limits and the report interval.
        clock (Callable[[], float]): Gives the time in seconds.
        judge (AgentStateJudge): Tells the state of each agent from the evidence.
        profile (Optional[DesktopProfile]): The desktop side of the AI tool, ``None`` when it has none.
        logger (Logger): The logger of the reporter.
        reports_built (int): How many reports were built.
        last_report_at (Optional[float]): The clock reading of the last report, ``None`` until armed.

    Notes:
        - It reads only the journal and the machine, and costs no model call (REQ-T06-06).
    """

    REACH_SKILL: ClassVar[str] = "tickets-run"

    def __init__(
        self,
        source: ProgressSource,
        meter: MachineMeter,
        printer: ProgressReportPrinter,
        config: Optional[OrchestratorConfig] = None,
        clock: Optional[Callable[[], float]] = None,
        judge: Optional[AgentStateJudge] = None,
        profile: Optional[DesktopProfile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reporter.

        Args:
            source (ProgressSource): What the report reads of the journal.
            meter (MachineMeter): What the report reads of the machine.
            printer (ProgressReportPrinter): Prints each report.
            config (Optional[OrchestratorConfig]): The limits and the interval, the defaults when ``None``.
            clock (Optional[Callable[[], float]]): Gives the time in seconds, ``time.monotonic`` when ``None``.
            judge (Optional[AgentStateJudge]): Judges the agents, a default one when ``None``.
            profile (Optional[DesktopProfile]): The desktop side of the AI tool, ``None`` when it has none.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.source = source
        self.meter = meter
        self.printer = printer
        self.config = config if config else OrchestratorConfig()
        self.clock = clock if clock else monotonic
        self.judge = judge if judge else AgentStateJudge()
        self.profile = profile
        self.logger = logger if logger else getLogger(__name__)
        self.reports_built: int = 0
        self.last_report_at: Optional[float] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def arm(self) -> None:
        """Start the clock of the run with one reading."""
        self.last_report_at = self.clock()
        self.logger.debug("Armed the progress report at %.1f.", self.last_report_at)

    def build_report(self) -> ProgressReport:
        """Build one report from the journal and the machine.

        Returns:
            ProgressReport: The report, without a snapshot when the journal cannot be read.
        """
        self.reports_built += 1
        snapshot: Optional[RunSnapshot] = None
        reach: Optional[TicketReach] = None
        try:
            snapshot = self.source.read()
        except SEProgressError as error:
            self.logger.warning("The journal could not be read for the report: %s.", type(error).__name__)
        if snapshot is not None:
            evidence: Optional[RunEvidence] = None
            try:
                evidence = self.source.evidence()
            except SEProgressError as error:
                self.logger.warning("The evidence could not be read for the report: %s.", type(error).__name__)
            snapshot = self.judge.judge(snapshot, evidence)
            reach = TicketReachBuilder().build(ticket=snapshot.ticket_id, skill=self.REACH_SKILL, profile=self.profile)
        return ProgressReport(
            number=self.reports_built, snapshot=snapshot, machine=self.meter.read(), limits=self.config, reach=reach
        )

    def report_now(self) -> ProgressReport:
        """Build and print one report.

        Returns:
            ProgressReport: The report printed.
        """
        report = self.build_report()
        self.printer.print_report(report)
        self.logger.info("Printed progress report %d.", report.number)
        return report

    def tick(self) -> bool:
        """Print one report when the interval has passed.

        Returns:
            bool: ``True`` when a report was printed.
        """
        now = self.clock()
        if self.last_report_at is None:
            self.last_report_at = now
            self.logger.debug("Not armed: the clock starts at %.1f.", now)
            return False
        if now - self.last_report_at >= self.config.report_interval_s:
            self.last_report_at = now
            self.logger.debug("The interval has passed at %.1f.", now)
            self.report_now()
            return True
        self.logger.debug("The interval has not passed at %.1f.", now)
        return False
