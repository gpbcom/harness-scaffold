from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.merge.merge import ExtensionMerge
from hscaffold.model.module.lifecycle.workflow.plan.plan import WorkflowUpdatePlan
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal


class WorkflowUpdatePreview(TerminalView[WorkflowUpdatePlan]):
    """Print the "Packs and catalogues" block of an upgrade preview through the terminal kit.

    Attributes:
        TITLE (ClassVar[str]): The title of the block.
        UP_TO_DATE (ClassVar[str]): The sentence of a plan with no update to apply.
        WORDS (ClassVar[Dict[PackKind, str]]): The word that opens the line of a change of each kind of pack.
        CHANGE_LINE (ClassVar[str]): The line of an update offered, before its differences.
        NOT_OFFERED_LINE (ClassVar[str]): The line of a pack refused for any reason but its engine range.
        INCOMPATIBLE_LINE (ClassVar[str]): The line of a pack refused for its engine range.
        TERM_LINE (ClassVar[str]): The line of one term of an update offered, under its change line.
        MERGE_LINE (ClassVar[str]): The line of one team extension merged with a newer base.
        OVERLAP_LINE (ClassVar[str]): The line of one overlap of a merge.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the screen.

    Notes:
        - Nothing is printed but through the console.
        - **The logs hold counts, never a detail that could quote a source.**
    """

    TITLE: ClassVar[str] = "Packs and catalogues"
    UP_TO_DATE: ClassVar[str] = "Already up to date."
    WORDS: ClassVar[Dict[PackKind, str]] = {PackKind.CATALOGUE: "catalogue", PackKind.WORKFLOW: "pack workflow"}
    CHANGE_LINE: ClassVar[str] = "{word} {name} {current} -> {offered}"
    NOT_OFFERED_LINE: ClassVar[str] = "{kind} {name} not offered: {detail}"
    INCOMPATIBLE_LINE: ClassVar[str] = "{kind} {name} incompatible: {detail}"
    TERM_LINE: ClassVar[str] = "  {term}"
    MERGE_LINE: ClassVar[str] = "{name} extends {base}: merged with {version}, {count} overlaps."
    OVERLAP_LINE: ClassVar[str] = (
        "? overlap   {name} {key} {setting}: keep the extension's (recommended), take the base's"
    )

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the preview.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _show_changes(self, changes: List[PackChange]) -> None:
        """Print each update offered: its versions and differences, then its source and licence terms.

        Args:
            changes (List[PackChange]): The updates, in the order to print.
        """
        for change in changes:
            line = self.CHANGE_LINE.format(
                word=self.WORDS[change.current.kind],
                name=change.current.name,
                current=change.current.version,
                offered=change.preview.pin.version,
            )
            self.console.line(LineKind.RUNNING, "   ".join([line, *change.differences]))
            for term in change.preview.terms():
                self.console.line(LineKind.INFORMATION, self.TERM_LINE.format(term=term))
        self.logger.debug("Printed %d change lines.", len(changes))

    def _show_refusals(self, refusals: List[PackRefusal]) -> None:
        """Print one line per pack refused.

        Args:
            refusals (List[PackRefusal]): The refusals, in the order to print.
        """
        for refusal in refusals:
            match refusal.reason:
                case PackRefusalReason.ENGINE_RANGE:
                    template = self.INCOMPATIBLE_LINE
                case _:
                    template = self.NOT_OFFERED_LINE
            line = template.format(kind=refusal.kind.value, name=refusal.name, detail=refusal.detail)
            self.console.line(LineKind.REFUSED, line)
        self.logger.debug("Printed %d refusal lines.", len(refusals))

    def _show_merges(self, merges: List[ExtensionMerge]) -> None:
        """Print one line per extension merged, then one line per overlap of its merge.

        Args:
            merges (List[ExtensionMerge]): The merges, in the order to print.
        """
        for merged in merges:
            name = merged.extension.name
            overlaps = merged.merge.overlaps
            line = self.MERGE_LINE.format(
                name=name, base=merged.extension.extends.name, version=merged.version, count=len(overlaps)
            )
            self.console.line(LineKind.INFORMATION, line)
            for overlap in overlaps:
                line = self.OVERLAP_LINE.format(name=name, key=overlap.key, setting=overlap.setting)
                self.console.line(LineKind.WARNING, line)
        self.logger.debug("Printed %d merge lines.", len(merges))

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: WorkflowUpdatePlan) -> None:
        """Print the block: the updates offered, the packs refused, the merges and whether all is up to date.

        Args:
            shown (WorkflowUpdatePlan): The plan to print.
        """
        if shown.changes or shown.refusals:
            self.console.line(LineKind.INFORMATION, self.TITLE)
            self._show_changes(shown.changes)
            self._show_refusals(shown.refusals)
            self._show_merges(shown.merges)
        if shown.idle:
            self.console.line(LineKind.INFORMATION, self.UP_TO_DATE)
        self.logger.info("Showed %d pack updates and %d refusals.", len(shown.changes), len(shown.refusals))
