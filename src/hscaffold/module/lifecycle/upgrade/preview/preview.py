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
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview


class PreviewScreen(TerminalView[ChangePreview]):
    """Print the preview of an upgrade through the terminal kit.

    Attributes:
        WORDS (ClassVar[Dict[ChangeKind, str]]): The word that opens the line of each kind of change.
        LINES (ClassVar[Dict[ChangeKind, LineKind]]): The badge of the line of each kind of change.
        UP_TO_DATE (ClassVar[str]): The sentence of a scope with nothing to change.
        command (str): The name of the command, written in the header.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console.
    """

    WORDS: ClassVar[Dict[ChangeKind, str]] = {
        ChangeKind.ADDED: "added",
        ChangeKind.CHANGED: "changed",
        ChangeKind.REMOVED: "removed",
        ChangeKind.DRIFTED: "drifted",
        ChangeKind.ORPHAN: "orphan",
        ChangeKind.UNCHANGED: "unchanged",
    }
    LINES: ClassVar[Dict[ChangeKind, LineKind]] = {
        ChangeKind.ADDED: LineKind.DONE,
        ChangeKind.CHANGED: LineKind.RUNNING,
        ChangeKind.REMOVED: LineKind.SKIPPED,
        ChangeKind.DRIFTED: LineKind.WARNING,
        ChangeKind.ORPHAN: LineKind.INFORMATION,
    }
    UP_TO_DATE: ClassVar[str] = "Already up to date."

    def __init__(
        self, command: str, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the screen.

        Args:
            command (str): The name of the command, written in the header.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)
        self.command = command

    ############################
    # Internal Helpers Methods #
    ############################

    def _title(self, preview: ChangePreview) -> str:
        """Build the title of the header.

        Args:
            preview (ChangePreview): The preview.

        Returns:
            str: The scope, then the engines when the target engine is set.
        """
        title = f"{preview.scope.value} scope"
        self.logger.debug("Built the title of the %s preview.", preview.scope.value)
        if preview.engine_to:
            title += f" · engine {preview.engine_from or 'none'} -> {preview.engine_to}"
        return title

    def _show(self, changes: List[FileChange]) -> None:
        """Print one line per change.

        Args:
            changes (List[FileChange]): The changes, in the order to print.
        """
        for change in changes:
            reason = f"  {change.reason}" if change.reason else ""
            self.console.line(self.LINES[change.kind], f"{self.WORDS[change.kind]}  {change.path}{reason}")
        self.logger.debug("Printed %d change lines.", len(changes))

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, preview: ChangePreview) -> None:
        """Print the preview: the header, the pending changes, the orphans and the drifted files.

        Args:
            preview (ChangePreview): The preview to print.
        """
        self.console.header(self.command, self._title(preview))
        if preview.is_up_to_date:
            managed = len([change for change in preview.changes if change.kind != ChangeKind.ORPHAN])
            self.console.text(f"{self.UP_TO_DATE} {managed} managed files, {preview.overrides_kept} overrides.")
            self._show(preview.orphans)
            self.logger.info("Showed an up-to-date preview.")
            return
        total = len(preview.pending) + len(preview.drifted)
        self.console.text(f"Changes to {total} managed files ({preview.unchanged_count} unchanged)")
        self._show(preview.pending)
        self._show(preview.orphans)
        self._show(preview.drifted)
        self.console.text(
            f"Overrides kept: {preview.overrides_kept}     Scope: {preview.scope.value}"
            f"     Manifest: {preview.manifest}"
        )
        self.logger.info("Showed %d pending changes.", len(preview.pending))
