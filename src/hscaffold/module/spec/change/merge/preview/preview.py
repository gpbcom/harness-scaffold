from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind


class SpecChangePreview(TerminalView[List[FileChange]]):
    """Print the files a merge would write, one line each, on a rich and on a plain console.

    Attributes:
        LINES (ClassVar[Dict[ChangeKind, LineKind]]): The badge of the line of each kind of change.
        logger (Logger): Logger instance.

    Notes:
        - Nothing is printed but through the console.
        - **The logs hold counts, never the content of a page.**
    """

    LINES: ClassVar[Dict[ChangeKind, LineKind]] = {
        ChangeKind.ADDED: LineKind.DONE,
        ChangeKind.CHANGED: LineKind.RUNNING,
        ChangeKind.REMOVED: LineKind.SKIPPED,
        ChangeKind.DRIFTED: LineKind.WARNING,
        ChangeKind.ORPHAN: LineKind.INFORMATION,
        ChangeKind.UNCHANGED: LineKind.INFORMATION,
    }

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the preview.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: List[FileChange]) -> None:
        """Print one line per file, then the count of files.

        Args:
            shown (List[FileChange]): The files the merge would write.
        """
        for change in shown:
            reason = f"  {change.reason}" if change.reason else ""
            self.console.line(self.LINES[change.kind], f"{change.kind.value}  {change.path}{reason}")
        noun = "file" if len(shown) == 1 else "files"
        self.console.text(f"{len(shown)} {noun} would be written.")
        self.logger.info("Showed %d file changes.", len(shown))
