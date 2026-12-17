from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk
from hscaffold.model.engine.managed.merge.merge import FileMerge


class MergeScreen(TerminalView[Sequence[FileMerge]]):
    """Print the "Merged three ways" block of the upgrade preview.

    Attributes:
        TITLE (ClassVar[str]): The title of the block.
        MERGED_LINE (ClassVar[str]): The line of a hunk where the engine's change is kept with the team's.
        OVERLAP_LINE (ClassVar[str]): The line of a hunk where both sides changed the same lines.
        UNMERGED_LINE (ClassVar[str]): The line of an engine change a declined merge leaves out.
        TEAM_SIDE (ClassVar[str]): The heading of the team's side of an overlap.
        ENGINE_SIDE (ClassVar[str]): The heading of the engine's side of an overlap.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console.
        - **The logs hold counts and paths, never the content of a line.**
    """

    TITLE: ClassVar[str] = "Merged three ways"
    MERGED_LINE: ClassVar[str] = "merged  {path}  line {line}: the engine's change kept with yours"
    OVERLAP_LINE: ClassVar[str] = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"
    UNMERGED_LINE: ClassVar[str] = "unmerged  {path}  line {line}: the engine's change was not merged"
    TEAM_SIDE: ClassVar[str] = "Your text, line {line}:"
    ENGINE_SIDE: ClassVar[str] = "The engine's text, line {line}:"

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

    def _show_lines(self, lines: Sequence[str]) -> None:
        """Print each line of a text without its line break.

        Args:
            lines (Sequence[str]): The lines, each with its line break.
        """
        for text in lines:
            self.console.text(text.rstrip("\n"))
        self.logger.debug("Printed %d lines of a side.", len(lines))

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: Sequence[FileMerge]) -> None:
        """Print the merged and the overlapping hunks of every merged file.

        Args:
            shown (Sequence[FileMerge]): The merged files, in the order to print.
        """
        if not shown:
            self.logger.debug("No merged file to show.")
            return
        self.console.text(self.TITLE)
        printed = 0
        for merge in shown:
            for hunk in merge.hunks:
                if hunk.kind == MergeHunkKind.MERGED and hunk.is_engine_change:
                    self.console.line(LineKind.RUNNING, self.MERGED_LINE.format(path=merge.path, line=hunk.start_line))
                    printed += 1
                elif hunk.kind == MergeHunkKind.OVERLAP:
                    self.console.line(LineKind.WARNING, self.OVERLAP_LINE.format(path=merge.path, line=hunk.start_line))
                    printed += 1
        self.logger.info("Showed %d hunks of %d merged files.", printed, len(shown))

    def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None:
        """Print both sides of an overlap, the team's text first.

        Args:
            merge (FileMerge): The merged file.
            hunk (MergeHunk): The overlapping hunk.
        """
        self.console.text(self.TEAM_SIDE.format(line=hunk.start_line))
        self._show_lines(hunk.team_lines)
        self.console.text(self.ENGINE_SIDE.format(line=hunk.start_line))
        self._show_lines(hunk.engine_lines)
        self.logger.info("Showed the overlap at line %d of %s.", hunk.start_line, merge.path)

    def display_unmerged(self, merge: FileMerge) -> None:
        """Print the engine's changes a declined merge leaves out.

        Args:
            merge (FileMerge): The merged file.
        """
        for hunk in merge.engine_changes:
            self.console.line(LineKind.INFORMATION, self.UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))
        self.logger.info("Showed %d unmerged changes of %s.", len(merge.engine_changes), merge.path)
