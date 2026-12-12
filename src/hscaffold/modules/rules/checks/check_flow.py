from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.modules.rules.checks.check import RuleCheck
from hscaffold.modules.rules.checks.check_report_screen import RuleReportScreen
from hscaffold.modules.rules.rules_flow import RulesFlow
from hscaffold.terminal.consoles.console import TerminalConsole


class RuleCheckFlow(RulesFlow):
    """The flow of ``hscaffold rule check``: read the rules, check them and print the report.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow runs.
        checker (RuleCheck): The check.
        screen (RuleReportScreen): The screen that prints the report.
        logger (Logger): The logger of the class.

    Notes:
        - **It writes no file**, so a second run changes nothing.
    """

    COMMAND: ClassVar[str] = "rule check"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        check: Optional[RuleCheck] = None,
        screen: Optional[RuleReportScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            check (Optional[RuleCheck]): The check to use, a new one when ``None``.
            screen (Optional[RuleReportScreen]): The screen to use, one on the console when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.checker = check if check else RuleCheck()
        self.screen = screen if screen else RuleReportScreen(self.console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, only: Optional[str] = None) -> ExitCode:
        """Check the rules and print the report.

        Args:
            only (Optional[str]): The one rule to check, every rule when ``None``.

        Returns:
            ExitCode: ``SUCCESS`` when the report passed, else ``FAILURE``.
        """
        config = self.harness()
        settings = self.settings(config)
        report = self.checker.inspect(self.root, settings, only)
        self.screen.show(report, config.project.name)
        if report.passed:
            self.logger.info("Every rule is enforced.")
            return ExitCode.SUCCESS
        self.logger.warning("The check found %d gaps.", len(report.findings))
        return ExitCode.FAILURE
