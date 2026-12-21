from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome


class LinterView(TerminalView[LinterOutcome]):
    """Print what the linter step extracted, through the terminal kit.

    Attributes:
        RULES_LINE (ClassVar[str]): The sentence of the number of rules, with ``count``.
        UNREAD_LINE (ClassVar[str]): The sentence of one file not read, with ``path``, ``read_by`` and ``message``.
        logger (Logger): The logger of the view.

    Notes:
        - **The view decides nothing**: it words the outcome, which holds no secret.
    """

    RULES_LINE: ClassVar[str] = "{count} rules extracted from the linter and formatter configuration."
    UNREAD_LINE: ClassVar[str] = "{path} not read by {read_by}: {message}"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: LinterOutcome) -> None:
        """Print the number of rules, then one line for each file not read.

        Args:
            shown (LinterOutcome): The outcome to print.
        """
        self.console.text(self.RULES_LINE.format(count=len(shown.rules)))
        for file in shown.unread:
            self.console.line(
                LineKind.WARNING, self.UNREAD_LINE.format(path=file.path, read_by=file.read_by, message=file.message)
            )
        self.logger.info("Showed %d rules and %d unread files.", len(shown.rules), len(shown.unread))
