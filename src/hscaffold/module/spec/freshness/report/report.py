from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessReportFormat, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding


class FreshnessReport:
    """Write the freshness report of the screens (S-F10-01), in text or JSON.

    Attributes:
        OFF_MESSAGE (ClassVar[str]): What is said when the project declares no graphical interface.
        CHECK_RANKS (ClassVar[Dict[FreshnessCheck, int]]): The place of each check among the findings of one state.
        console (TerminalConsole): The console the report is written through.
        logger (Logger): Logger instance.
    """

    OFF_MESSAGE: ClassVar[str] = "No graphical interface declared: nothing to check."
    CHECK_RANKS: ClassVar[Dict[FreshnessCheck, int]] = {
        FreshnessCheck.PAGE: 0,
        FreshnessCheck.MANIFEST: 1,
        FreshnessCheck.MOCKUP: 2,
        FreshnessCheck.SCREENSHOT: 3,
    }

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Initialise the report.

        Args:
            console (TerminalConsole): The console the report is written through.
            logger (Optional[Logger]): Logger instance.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _key(self, finding: FreshnessFinding) -> Tuple[bool, str, str, int, str, str, str]:
        """Build the sort key of a finding.

        Args:
            finding (FreshnessFinding): The finding.

        Returns:
            Tuple[bool, str, str, int, str, str, str]: Failures first, then screen, state, check, device, theme, path.

        Notes:
            - Runs for every event: the findings are logged by ``write_findings``.
        """
        return (
            finding.status is not FreshnessStatus.FAIL,
            finding.screen or "",
            finding.state or "",
            self.CHECK_RANKS[finding.check],
            finding.device or "",
            finding.theme or "",
            finding.path or "",
        )

    def _count(self, findings: Sequence[FreshnessFinding], status: FreshnessStatus) -> int:
        """Count the findings of one status.

        Args:
            findings (Sequence[FreshnessFinding]): The findings.
            status (FreshnessStatus): The status to count.

        Returns:
            int: The number of findings with that status.
        """
        return len([finding for finding in findings if finding.status is status])

    def _write_json(self, findings: Sequence[FreshnessFinding], off: bool) -> None:
        """Write the JSON form of the report.

        Args:
            findings (Sequence[FreshnessFinding]): The findings, in order.
            off (bool): Whether the project declares no graphical interface.
        """
        report: Dict[str, Union[List[Dict[str, Optional[str]]], int, bool]] = {
            "findings": [finding.model_dump(mode="json") for finding in findings],
            "failures": self._count(findings, FreshnessStatus.FAIL),
            "notes": self._count(findings, FreshnessStatus.NOTE),
            "off": off,
        }
        self.logger.debug("Writing the JSON form of the report.")
        self.console.write(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True))

    def _write_text(self, findings: Sequence[FreshnessFinding], screens: int, states: int) -> None:
        """Write the text form of the report.

        Args:
            findings (Sequence[FreshnessFinding]): The findings, in order.
            screens (int): The number of screens checked.
            states (int): The number of states checked.

        Notes:
            - Plain mode writes the finding lines only, so nothing for a clean project.
        """
        plain = self.console.probe.is_plain()
        self.logger.debug("Writing the text form of the report, plain: %s.", plain)
        if not plain:
            self.console.write(f"Checking {screens} screens, {states} states")
        for finding in findings:
            self.console.write(self.line(finding))
        if not plain:
            self._write_result(findings, states)

    def _write_result(self, findings: Sequence[FreshnessFinding], states: int) -> None:
        """Write the result lines shown on a terminal.

        Args:
            findings (Sequence[FreshnessFinding]): The findings.
            states (int): The number of states checked.
        """
        failures = [finding for finding in findings if finding.status is FreshnessStatus.FAIL]
        if failures:
            failed = len({finding.screen for finding in failures if finding.screen is not None})
            self.logger.debug("Writing a failed result.")
            self.console.write(f"Result  FAIL: {len(failures)} gaps in {failed} screens. Exit code 1.")
            return
        self.logger.debug("Writing a passed result.")
        self.console.write(f"ok  {states} states, all complete and fresh")
        self.console.write("Result  ok")

    ############################
    # Publicly Exposed Methods #
    ############################

    def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]:
        """Sort findings, failures first, then by screen, state, check, device, theme and path.

        Args:
            findings (Sequence[FreshnessFinding]): The findings.

        Returns:
            List[FreshnessFinding]: The sorted findings.
        """
        return sorted(findings, key=self._key)

    def line(self, finding: FreshnessFinding) -> str:
        """Build the line of one finding.

        Args:
            finding (FreshnessFinding): The finding.

        Returns:
            str: The parts of the line, starting with the status word, joined by two spaces.

        Notes:
            - Runs for every event: the findings are logged by ``write_findings``.
        """
        parts = [
            finding.status.value.upper(),
            finding.screen or "-",
            f"state {finding.state or '-'}",
            finding.check.value,
            finding.problem.value,
        ]
        if finding.device:
            parts.append(f"{finding.device} {finding.theme}" if finding.theme else finding.device)
        parts.append(finding.message)
        if finding.hint:
            parts.append(f"run: {finding.hint}")
        return "  ".join(parts)

    def write_off(self, report_format: FreshnessReportFormat) -> None:
        """Write that there is nothing to check, the capability being off.

        Args:
            report_format (FreshnessReportFormat): The format of the report.
        """
        self.logger.info("Reporting that no graphical interface is declared.")
        match report_format:
            case FreshnessReportFormat.JSON:
                self._write_json([], True)
            case FreshnessReportFormat.TEXT:
                self.console.write(self.OFF_MESSAGE)

    def write_findings(
        self,
        findings: Sequence[FreshnessFinding],
        report_format: FreshnessReportFormat,
        screens: int,
        states: int,
    ) -> None:
        """Write the report of one check, the findings in the order given.

        Args:
            findings (Sequence[FreshnessFinding]): The findings.
            report_format (FreshnessReportFormat): The format of the report.
            screens (int): The number of screens checked.
            states (int): The number of states checked.
        """
        self.logger.info(
            "Reporting %d failures and %d notes on %d screens and %d states.",
            self._count(findings, FreshnessStatus.FAIL),
            self._count(findings, FreshnessStatus.NOTE),
            screens,
            states,
        )
        match report_format:
            case FreshnessReportFormat.JSON:
                self._write_json(findings, False)
            case FreshnessReportFormat.TEXT:
                self._write_text(findings, screens, states)
