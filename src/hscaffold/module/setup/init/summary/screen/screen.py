from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.setup.summary.summary import SetupSummary


class SummaryScreen(TerminalView[SetupSummary]):
    """Print the summary of the setup (S-F1-03) through the terminal kit.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command, written in the header.
        TITLE (ClassVar[str]): The title of the header.
        LABELS (ClassVar[Dict[str, str]]): The label of each answer key.
        PATHS_SHOWN (ClassVar[int]): The count of paths shown for each group.
        CLASH_ACTION (ClassVar[str]): The next step offered when files clash.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console, nothing is asked and no file is written.
    """

    COMMAND: ClassVar[str] = "init"
    TITLE: ClassVar[str] = "Summary"
    LABELS: ClassVar[Dict[str, str]] = {
        "project": "Project",
        "languages": "Languages",
        "git": "Git host",
        "project-management": "Management",
        "ai-tools": "AI tools",
        "modules": "Modules",
    }
    PATHS_SHOWN: ClassVar[int] = 3
    CLASH_ACTION: ClassVar[str] = "Choose one source for it or change the answers of the step that chose them."

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _show_groups(self, summary: SetupSummary) -> None:
        """Print one line per group of files.

        Args:
            summary (SetupSummary): The summary.
        """
        for group in summary.groups:
            count = len(group.paths)
            label = "1 file" if count == 1 else f"{count} files"
            paths = ", ".join(group.paths[: self.PATHS_SHOWN])
            more = " ..." if count > self.PATHS_SHOWN else ""
            self.console.text(f"{group.source}  {label}  {paths}{more}")
        self.logger.debug("Printed %d group lines.", len(summary.groups))

    def _show_notices(self, summary: SetupSummary) -> None:
        """Print the skipped choices, the warnings and the clashes.

        Args:
            summary (SetupSummary): The summary.
        """
        for item in summary.skipped:
            self.console.line(LineKind.SKIPPED, item)
        for warning in summary.warnings:
            self.console.line(LineKind.WARNING, warning)
        for clash in summary.clashes:
            self.console.line(LineKind.FAILED, f"{' and '.join(clash.sources)} both write {clash.path}")
        if summary.clashes:
            self.console.line(LineKind.NEXT_STEP, self.CLASH_ACTION)
        self.logger.debug("Printed %d clashes.", len(summary.clashes))

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, summary: SetupSummary) -> None:
        """Print the summary: the answers, the files, the skipped choices, the warnings and the clashes.

        Args:
            summary (SetupSummary): The summary to print.
        """
        self.console.header(self.COMMAND, self.TITLE)
        self.console.text(f"Folder {summary.folder}")
        rows = [(self.LABELS.get(key, key), value) for key, value in summary.answers.items()]
        self.console.table(rows, ("Answer", "Value"))
        self.console.text(f"Will write {summary.file_count} files in {len(summary.folders)} folders")
        self._show_groups(summary)
        self._show_notices(summary)
        self.logger.info("Showed the summary of %d files.", summary.file_count)
