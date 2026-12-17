from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion


class ScanQuestionView(TerminalView[SafetyScanQuestion]):
    """Prints a safety scan finding as a clarification question or as a warning line.

    Attributes:
        LABELS (Dict[SafetyScanAnswer, str]): The label of each option in a question.
        SHORT_LABELS (Dict[SafetyScanAnswer, str]): The label of each option in a warning line.
        console (TerminalConsole): The console that writes.
        logger (Logger): The logger of the class.

    Notes:
        - **Only the fields of the finding are printed, never the scanned line** (NFR-SEC-02).
    """

    LABELS: ClassVar[Dict[SafetyScanAnswer, str]] = {
        SafetyScanAnswer.SKIP: "Leave the file out of this write",
        SafetyScanAnswer.WRITE: "Write it as it is",
        SafetyScanAnswer.OTHER: "Another answer (type it)",
    }
    SHORT_LABELS: ClassVar[Dict[SafetyScanAnswer, str]] = {
        SafetyScanAnswer.SKIP: "leave the file out",
        SafetyScanAnswer.WRITE: "write it as it is",
        SafetyScanAnswer.OTHER: "another answer",
    }

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to write to, or ``None`` for a new one.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, question: SafetyScanQuestion) -> None:
        """Print a finding as the engine's clarification question.

        Args:
            question (SafetyScanQuestion): The question to print.
        """
        finding = question.finding
        self.console.text(f"Clarification (scan) in {finding.path}, line {finding.line}")
        self.console.text(f"{finding.what}.")
        for number, option in enumerate(question.options, start=1):
            prefix = "(Recommended) " if number == 1 else ""
            self.console.text(f"  {number}. {prefix}{self.LABELS[option]}")
        self.logger.info("Printed a question for %s.", finding.location)

    def warning(self, question: SafetyScanQuestion) -> None:
        """Print a finding as one warning line, for a run with no terminal.

        Args:
            question (SafetyScanQuestion): The question to print as a warning.
        """
        finding = question.finding
        first = self.SHORT_LABELS[question.options[0]]
        others = ", ".join(self.SHORT_LABELS[option] for option in question.options[1:])
        self.console.line(
            LineKind.WARNING,
            f"clarification (scan) {finding.location} {finding.what}. Options: {first} (recommended), {others}.",
        )
        self.logger.info("Printed a warning for %s.", finding.location)
