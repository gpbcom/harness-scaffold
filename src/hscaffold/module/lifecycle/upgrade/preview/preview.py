from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview


class UpgradePreview(TerminalView[ChangePreview]):
    """Print the preview of an upgrade, its changes and its three-way merges, through the terminal kit.

    Attributes:
        WORDS (ClassVar[Dict[ChangeKind, str]]): The word that opens the line of each kind of change.
        LINES (ClassVar[Dict[ChangeKind, LineKind]]): The badge of the line of each kind of change.
        UP_TO_DATE (ClassVar[str]): The sentence of a scope with nothing to change.
        MERGE_TITLE (ClassVar[str]): The title of the block of the three-way merges.
        MERGED_LINE (ClassVar[str]): The line of a hunk where the engine's change is kept with the team's.
        OVERLAP_LINE (ClassVar[str]): The line of a hunk where both sides changed the same lines.
        UNMERGED_LINE (ClassVar[str]): The line of an engine change a declined merge leaves out.
        TEAM_SIDE (ClassVar[str]): The heading of the team's side of an overlap.
        ENGINE_SIDE (ClassVar[str]): The heading of the engine's side of an overlap.
        KEY_SWITCH_LINE (ClassVar[str]): The line of a file that is merged key by key from now on.
        command (str): The name of the command, written in the header.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console.
        - **The logs hold counts and paths, never the content of a line.**
    """

    WORDS: ClassVar[Dict[ChangeKind, str]] = {
        ChangeKind.ADDED: "added",
        ChangeKind.CHANGED: "changed",
        ChangeKind.REMOVED: "removed",
        ChangeKind.DRIFTED: "drifted",
        ChangeKind.ORPHAN: "orphan",
        ChangeKind.UNCHANGED: "unchanged",
        ChangeKind.KEPT: "kept",
    }
    LINES: ClassVar[Dict[ChangeKind, LineKind]] = {
        ChangeKind.ADDED: LineKind.DONE,
        ChangeKind.CHANGED: LineKind.RUNNING,
        ChangeKind.REMOVED: LineKind.SKIPPED,
        ChangeKind.DRIFTED: LineKind.WARNING,
        ChangeKind.ORPHAN: LineKind.INFORMATION,
        ChangeKind.KEPT: LineKind.INFORMATION,
    }
    UP_TO_DATE: ClassVar[str] = "Already up to date."
    MERGE_TITLE: ClassVar[str] = "Merged three ways"
    MERGED_LINE: ClassVar[str] = "merged  {path}  line {line}: the engine's change kept with yours"
    OVERLAP_LINE: ClassVar[str] = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"
    UNMERGED_LINE: ClassVar[str] = "unmerged  {path}  line {line}: the engine's change was not merged"
    TEAM_SIDE: ClassVar[str] = "Your text, line {line}:"
    ENGINE_SIDE: ClassVar[str] = "The engine's text, line {line}:"
    KEY_SWITCH_LINE: ClassVar[str] = "switch  {path}  merged key by key from now on, your team's keys are kept"

    def __init__(
        self, command: str, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the preview.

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

    def _show_changes(self, changes: List[FileChange]) -> None:
        """Print one line per change.

        Args:
            changes (List[FileChange]): The changes, in the order to print.
        """
        for change in changes:
            reason = f"  {change.reason}" if change.reason else ""
            self.console.line(self.LINES[change.kind], f"{self.WORDS[change.kind]}  {change.path}{reason}")
        self.logger.debug("Printed %d change lines.", len(changes))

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

    def display(self, preview: ChangePreview) -> None:
        """Print the preview: the header, the pending changes, the orphans, the drifted and the kept files.

        Args:
            preview (ChangePreview): The preview to print.
        """
        self.console.header(self.command, self._title(preview))
        if preview.is_up_to_date:
            others = (ChangeKind.ORPHAN, ChangeKind.KEPT)
            managed = len([change for change in preview.changes if change.kind not in others])
            self.console.text(f"{self.UP_TO_DATE} {managed} managed files, {preview.overrides_kept} overrides.")
            self._show_changes(preview.orphans)
            self._show_changes(preview.kept)
            self.logger.info("Showed an up-to-date preview.")
            return
        total = len(preview.pending) + len(preview.drifted)
        self.console.text(f"Changes to {total} managed files ({preview.unchanged_count} unchanged)")
        self._show_changes(preview.pending)
        self._show_changes(preview.orphans)
        self._show_changes(preview.drifted)
        self._show_changes(preview.kept)
        self.console.text(
            f"Overrides kept: {preview.overrides_kept}     Scope: {preview.scope.value}"
            f"     Manifest: {preview.manifest}"
        )
        self.logger.info("Showed %d pending changes.", len(preview.pending))

    def display_key_switch(self, paths: Sequence[str]) -> None:
        """Print one line per file that switches from being managed whole to key by key.

        Args:
            paths (Sequence[str]): The paths of the files, in the order to print.
        """
        for path in paths:
            self.console.line(LineKind.INFORMATION, self.KEY_SWITCH_LINE.format(path=path))
        self.logger.info("Showed %d files switching to key by key.", len(paths))

    def display_merges(self, merges: Sequence[FileMerge]) -> None:
        """Print the "Merged three ways" block: the merged and the overlapping hunks of every merged file.

        Args:
            merges (Sequence[FileMerge]): The merged files, in the order to print.
        """
        if not merges:
            self.logger.debug("No merged file to show.")
            return
        self.console.text(self.MERGE_TITLE)
        printed = 0
        for merge in merges:
            for hunk in merge.hunks:
                if hunk.kind == MergeHunkKind.MERGED and hunk.is_engine_change:
                    self.console.line(LineKind.RUNNING, self.MERGED_LINE.format(path=merge.path, line=hunk.start_line))
                    printed += 1
                elif hunk.kind == MergeHunkKind.OVERLAP:
                    self.console.line(LineKind.WARNING, self.OVERLAP_LINE.format(path=merge.path, line=hunk.start_line))
                    printed += 1
        self.logger.info("Showed %d hunks of %d merged files.", printed, len(merges))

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
