from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap


class InstructionView(TerminalView[InstructionExtraction]):
    """Print what the instruction step read and what it did not, through the terminal kit.

    Attributes:
        SUMMARY_LINE (ClassVar[str]): The sentence that counts what was read.
        GAP_LINE (ClassVar[str]): The sentence of a file not read.
        SIZE_LINE (ClassVar[str]): The sentence of a file too large to read.
        INCLUDE_LINE (ClassVar[str]): The sentence of an include not followed.
        logger (Logger): The logger of the view.

    Notes:
        - **No statement or excerpt is printed.**
    """

    SUMMARY_LINE: ClassVar[str] = "Read {files} instruction files: {rules} rules, {context} lines of context."
    GAP_LINE: ClassVar[str] = "Not read: {path} ({reason})."
    SIZE_LINE: ClassVar[str] = "Not read: {path} ({reason}, {size_bytes} bytes)."
    INCLUDE_LINE: ClassVar[str] = "Include not followed: {target} in {path}, line {line} ({reason})."

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to print through, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap_text(self, gap: InstructionGap) -> str:
        """Word one gap.

        Args:
            gap (InstructionGap): The gap.

        Returns:
            str: The sentence that fits the gap's reason.
        """
        reason = gap.reason.value
        self.logger.debug("Worded a %s gap.", reason)
        if gap.reason in (InstructionGapReason.MISSING_INCLUDE, InstructionGapReason.OUTSIDE_PROJECT):
            return self.INCLUDE_LINE.format(target=gap.target, path=gap.path, line=gap.line, reason=reason)
        if gap.reason == InstructionGapReason.TOO_LARGE:
            return self.SIZE_LINE.format(path=gap.path, reason=reason, size_bytes=gap.size_bytes)
        return self.GAP_LINE.format(path=gap.path, reason=reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: InstructionExtraction) -> None:
        """Print the counts, then each gap as a warning.

        Args:
            shown (InstructionExtraction): The extraction to print.
        """
        self.console.line(
            LineKind.INFORMATION,
            self.SUMMARY_LINE.format(files=len(shown.files_read), rules=len(shown.rules), context=len(shown.context)),
        )
        for gap in shown.gaps:
            self.console.line(LineKind.WARNING, self._gap_text(gap))
        self.logger.info("Showed %d files read with %d gaps.", len(shown.files_read), len(shown.gaps))
