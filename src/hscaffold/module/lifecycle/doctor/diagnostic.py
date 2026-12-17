from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic


class DiagnosticPrinter(TerminalView[Diagnostic]):
    """Prints a diagnostic as the doctor report of S-F3-02, through the terminal console only.

    Attributes:
        STATUS_WORDS (ClassVar[Dict[CheckStatus, str]]): The word written for each status.
        STATUS_LINES (ClassVar[Dict[CheckStatus, LineKind]]): The line kind written for each status.
        SECTION_TITLES (ClassVar[Dict[CheckSection, str]]): The title of each section.
        SECTION_SCOPES (ClassVar[Dict[CheckSection, AiToolScope]]): The scope each scope section stands for.
        HEALTHY (ClassVar[str]): The last line of a report with no problem and no warning.
        console (TerminalConsole): The console that writes.
        logger (Logger): Logger instance.
    """

    STATUS_WORDS: ClassVar[Dict[CheckStatus, str]] = {
        CheckStatus.OK: "ok",
        CheckStatus.WARN: "warn",
        CheckStatus.FAIL: "FAIL",
        CheckStatus.INFO: "info",
    }
    STATUS_LINES: ClassVar[Dict[CheckStatus, LineKind]] = {
        CheckStatus.OK: LineKind.DONE,
        CheckStatus.WARN: LineKind.WARNING,
        CheckStatus.FAIL: LineKind.FAILED,
        CheckStatus.INFO: LineKind.INFORMATION,
    }
    SECTION_TITLES: ClassVar[Dict[CheckSection, str]] = {
        CheckSection.PROJECT_SCOPE: "Project scope (.)",
        CheckSection.GLOBAL_SCOPE: "Global scope (~)",
        CheckSection.DRIFT: "Drift",
        CheckSection.BOTH_SCOPES: "Same file in both scopes",
        CheckSection.GIT_HOST: "Git host",
    }
    SECTION_SCOPES: ClassVar[Dict[CheckSection, AiToolScope]] = {
        CheckSection.PROJECT_SCOPE: AiToolScope.PROJECT,
        CheckSection.GLOBAL_SCOPE: AiToolScope.GLOBAL,
    }
    HEALTHY: ClassVar[str] = "Result: healthy"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the printer.

        Args:
            console (Optional[TerminalConsole]): The console to write to, or ``None`` for a new one.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_section(self, diagnostic: Diagnostic, section: CheckSection) -> None:
        """Print one section, when it has something to show.

        Args:
            diagnostic (Diagnostic): The diagnostic.
            section (CheckSection): The section to print.
        """
        checks = [check for check in diagnostic.checks if check.section == section]
        scope = self.SECTION_SCOPES.get(section)
        listed = scope is not None and scope.value in diagnostic.manifests
        if not checks and not listed:
            self.logger.debug("Section %s has nothing to print.", section.value)
            return
        self.console.text(self.SECTION_TITLES[section])
        if scope is not None and listed:
            self.console.text(f"  manifest {diagnostic.manifests[scope.value]}")
        for check in checks:
            self.console.line(
                self.STATUS_LINES[check.status],
                f"{self.STATUS_WORDS[check.status]}  {check.subject}  {check.detail}",
            )
            if check.fix:
                self.console.line(LineKind.NEXT_STEP, f"fix: {check.fix}")

    def _result(self, diagnostic: Diagnostic) -> str:
        """Build the last line of the report.

        Args:
            diagnostic (Diagnostic): The diagnostic.

        Returns:
            str: The healthy line, or the counts with the exit code.
        """
        if diagnostic.problems == 0 and diagnostic.warnings == 0 and diagnostic.usage_error is None:
            self.logger.debug("The installation is healthy.")
            return self.HEALTHY
        return (
            f"Result: {diagnostic.problems} problems, {diagnostic.warnings} warnings, "
            f"exit code {int(diagnostic.exit_code)}"
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, diagnostic: Diagnostic) -> None:
        """Print the doctor report.

        Args:
            diagnostic (Diagnostic): The diagnostic to print.

        Notes:
            - Everything goes through the console, in the order of S-F3-02.
        """
        self.console.header("doctor", f"engine {diagnostic.engine_version}")
        if diagnostic.usage_error:
            self.console.line(LineKind.FAILED, diagnostic.usage_error)
            if diagnostic.usage_fix:
                self.console.line(LineKind.NEXT_STEP, diagnostic.usage_fix)
        order: List[CheckSection] = [
            CheckSection.PROJECT_SCOPE,
            CheckSection.GLOBAL_SCOPE,
            CheckSection.DRIFT,
            CheckSection.BOTH_SCOPES,
            CheckSection.GIT_HOST,
        ]
        for section in order:
            self._write_section(diagnostic, section)
        self.console.text(self._result(diagnostic))
        self.logger.info("Printed the doctor report of %d checks.", len(diagnostic.checks))
