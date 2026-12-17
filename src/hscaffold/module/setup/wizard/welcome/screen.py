from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult


class WelcomeScreen:
    """The first screen of ``hscaffold init``: the title, the machine check and the wait for Enter (S-F1-01).

    Attributes:
        TITLE (ClassVar[str]): The title of the setup.
        START_LINE (ClassVar[str]): The line that asks the person to start.
        console (TerminalConsole): The writer of the screen.
        logger (Logger): The logger of the screen.
    """

    TITLE: ClassVar[str] = "Harness-Scaffold project setup"
    START_LINE: ClassVar[str] = "Press Enter to start, Ctrl+C to cancel."

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (TerminalConsole): The writer of the screen.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_result(self, result: CheckResult) -> None:
        """Write one result as a line of its kind.

        Args:
            result (CheckResult): The result.
        """
        match result.status:
            case CheckStatus.OK:
                kind = LineKind.DONE
            case CheckStatus.WARN:
                kind = LineKind.WARNING
            case CheckStatus.FAIL:
                kind = LineKind.FAILED
        self.logger.debug("Writing the %s line of %s.", kind.value, result.name)
        self.console.line(kind, f"{result.status.value} {result.name}: {result.detail}")

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(self, version: str, results: Sequence[CheckResult]) -> None:
        """Write the header, the introduction and the machine check.

        Args:
            version (str): The version of the engine.
            results (Sequence[CheckResult]): The results of the machine check.
        """
        self.logger.debug("Showing the welcome screen with %d results.", len(results))
        self.console.header(f"hscaffold {version}", self.TITLE)
        self.console.write("Set up the harness and the skeleton of a new project.")
        self.console.write("Nothing is written until you confirm the summary.")
        self.console.write("Machine check")
        for result in results:
            self._write_result(result)

    def show_folder(self, result: CheckResult) -> None:
        """Write the folder check.

        Args:
            result (CheckResult): The result of the folder check.
        """
        self.logger.debug("Showing the folder check.")
        self.console.write("Folder check")
        self._write_result(result)

    def wait(self) -> None:
        """Write the start line and read one line."""
        self.logger.debug("Waiting for Enter.")
        self.console.write(self.START_LINE)
        self.console.read("")
