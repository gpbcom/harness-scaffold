from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.model.module.adoption.importer.plan.plan import ImportPlan


class ImportView:
    """Print the preview and the report of an import in the terminal, through the console.

    Attributes:
        CREATE_LINE (ClassVar[str]): The line of a page to create.
        REPLACE_LINE (ClassVar[str]): The line of a page to replace.
        SKIPPED_LINE (ClassVar[str]): The line of an item not imported.
        CHANGE_LINE (ClassVar[str]): The line of a change with its counts.
        CREATED_LINE (ClassVar[str]): The line of a page created.
        REPLACED_LINE (ClassVar[str]): The line of a page replaced.
        CHANGE_NOTE (ClassVar[str]): The note that a change needs its roadmap ticket.
        console (TerminalConsole): The console the view writes through.
        logger (Logger): Logger instance.

    Notes:
        - It writes through the console and reads nothing.
        - **No content of a page is written**, only IDs, paths and counts.
    """

    CREATE_LINE: ClassVar[str] = "create {kind} {title} (from {source_id})"
    REPLACE_LINE: ClassVar[str] = "replace {page_id} at {path} (from {source_id})"
    SKIPPED_LINE: ClassVar[str] = "not imported {source_id}, {file} line {line}: {reason}"
    CHANGE_LINE: ClassVar[str] = "change {name}: {added} added, {modified} modified, {removed} removed"
    CREATED_LINE: ClassVar[str] = "created {page_id} at {path}"
    REPLACED_LINE: ClassVar[str] = "replaced {path}"
    CHANGE_NOTE: ClassVar[str] = "Each change needs its roadmap ticket before spec change uses it."  # noqa: E501

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (TerminalConsole): The console to write through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skipped(self, item: ImportItem) -> str:
        """Word an item that is not imported.

        Args:
            item (ImportItem): The item.

        Returns:
            str: Its source ID, file, line and reason.
        """
        return self.SKIPPED_LINE.format(
            source_id=item.source_id, file=item.file, line=item.line, reason=item.reason or "unknown"
        )

    def _change(self, change: ImportedChange) -> str:
        """Word a change with its counts.

        Args:
            change (ImportedChange): The change.

        Returns:
            str: Its name and the counts of its added, modified and removed requirements.
        """
        return self.CHANGE_LINE.format(
            name=change.name, added=len(change.added), modified=len(change.modified), removed=len(change.removed)
        )

    def _rest(self, plan: ImportPlan) -> None:
        """Write what was not imported, then each change.

        Args:
            plan (ImportPlan): The plan.
        """
        self.logger.debug("Writing %d items not imported and %d changes.", len(plan.not_imported), len(plan.changes))
        for item in plan.not_imported:
            self.console.line(LineKind.SKIPPED, self._skipped(item))
        for change in plan.changes:
            self.console.line(LineKind.INFORMATION, self._change(change))

    ############################
    # Publicly Exposed Methods #
    ############################

    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None:
        """Write what the import would do.

        Args:
            plan (ImportPlan): The plan.
            import_map (ImportMap): The map of what was imported before, for the pages to replace.
        """
        paths = {entry.key: entry.value for entry in import_map.pages}
        for item in plan.create:
            self.console.line(
                LineKind.INFORMATION,
                self.CREATE_LINE.format(kind=item.kind, title=item.title, source_id=item.source_id),
            )
        for item in plan.replace:
            page_id = import_map.page_of(item.source_id) or "unknown"
            self.console.line(
                LineKind.INFORMATION,
                self.REPLACE_LINE.format(page_id=page_id, path=paths.get(page_id, "unknown"), source_id=item.source_id),
            )
        self._rest(plan)
        self.logger.debug("Previewed %d pages to create and %d to replace.", len(plan.create), len(plan.replace))

    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None:
        """Write what the import did.

        Args:
            created (Sequence[Tuple[str, str]]): The page ID and path of each page created.
            replaced (Sequence[str]): The path of each page replaced.
            plan (ImportPlan): The plan.
        """
        for page_id, path in created:
            self.console.line(LineKind.DONE, self.CREATED_LINE.format(page_id=page_id, path=path))
        for path in replaced:
            self.console.line(LineKind.DONE, self.REPLACED_LINE.format(path=path))
        self._rest(plan)
        if plan.changes:
            self.console.line(LineKind.NEXT_STEP, self.CHANGE_NOTE)
        self.logger.info("Reported %d pages created and %d replaced.", len(created), len(replaced))
