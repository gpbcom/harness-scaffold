from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.adoption.importer.exception import SEImporterPageUnwritable, SEImporterSpecsMissing
from hscaffold.module.adoption.importer.map.map import ImportMapFile
from hscaffold.module.adoption.importer.page.page import ImportedPage
from hscaffold.module.adoption.importer.plan.plan import ImportPlanner
from hscaffold.module.adoption.importer.source.bmad.bmad import BmadReader
from hscaffold.module.adoption.importer.source.openspec.openspec import OpenSpecReader
from hscaffold.module.adoption.importer.source.source import ImportSourceReader
from hscaffold.module.adoption.importer.view.view import ImportView
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.backup.backup import BackupFolder
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.page.creation import SpecPageCreation


class SourceImport:
    """The import of one BMAD or OpenSpec project into the specifications (UC-F2-08).

    Attributes:
        COMMAND (ClassVar[str]): The command named when a replacement is declined.
        UNATTENDED (ClassVar[str]): The line printed when there is no terminal to confirm the import.
        QUESTION (ClassVar[str]): The question asked before the pages are written.
        REPLACE_QUESTION (ClassVar[str]): The question asked before a page is replaced.
        STAMP_FORMAT (ClassVar[str]): The format of the name of a backup, a UTC timestamp.
        roots (ScopeRoots): The root folder of each scope, the project one is used.
        source (ImportSource): The kind of project to import.
        folder (str): The specifications folder relative to the project root.
        assume_yes (bool): Whether ``--yes`` was given.
        console (TerminalConsole): The console to ask and print through.
        logger (Logger): Logger instance.

    Notes:
        - It is no runnable: ``ImporterStep`` creates it in ``perform``.
        - **The files of the source are only read**, and no content of a page is logged.
    """

    COMMAND: ClassVar[str] = "adopt --from"
    UNATTENDED: ClassVar[str] = (
        "Nothing written: no terminal to confirm. "  # noqa: E501
        "Run hscaffold adopt --from {source} in a terminal to write the changes."
    )
    QUESTION: ClassVar[str] = "write the imported pages?"
    REPLACE_QUESTION: ClassVar[str] = "replace {path}? A backup is saved first."
    STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"

    def __init__(
        self,
        roots: ScopeRoots,
        source: ImportSource,
        folder: Optional[str] = None,
        assume_yes: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the import.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            source (ImportSource): The kind of project to import.
            folder (Optional[str]): The specifications folder relative to the project, ``docs/specs`` when ``None``.
            assume_yes (bool): Whether ``--yes`` was given.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.source = source
        self.folder = folder if folder is not None else SpecFlow.DEFAULT_FOLDER
        self.assume_yes = assume_yes
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, path: Path, text: str) -> None:
        """Write a page.

        Args:
            path (Path): The file.
            text (str): The text.

        Raises:
            SEImporterPageUnwritable: If the file cannot be written.
        """
        try:
            TextFile().write(path, text)
        except SETextFileError as error:
            self.logger.error("Cannot write %s: %s.", path.name, type(error).__name__)
            raise SEImporterPageUnwritable(
                f"Cannot write the page {path.name}.",
                "Check that the specifications folder is writable.",
            ) from error

    def _fill(self, path: Path, item: ImportItem) -> None:
        """Rewrite a page with the block of an item.

        Args:
            path (Path): The page.
            item (ImportItem): The item.
        """
        text = TextFile().read(path)
        self.logger.debug("Filling the page %s with %s.", path.name, item.source_id)
        self._write(path, ImportedPage().filled(text, item))

    ############################
    # Publicly Exposed Methods #
    ############################

    def reader(self) -> ImportSourceReader:
        """Give the reader of the source.

        Returns:
            ImportSourceReader: The reader of BMAD or OpenSpec projects.
        """
        match self.source:
            case ImportSource.BMAD:
                return BmadReader()
            case ImportSource.OPENSPEC:
                return OpenSpecReader()

    def import_source(self) -> ExitCode:
        """Import the source into the specifications.

        Returns:
            ExitCode: ``SUCCESS`` when the pages were written or nothing was to write, otherwise what the person's
                answer says.

        Raises:
            SEImporterLayoutUnknown: If the source folder is missing or its layout is unknown.
            SEImporterSpecsMissing: If ``harness.yaml`` or the specifications folder is missing.
            SEImporterPageUnwritable: If a page cannot be written.
        """
        root = self.roots.project
        reading = self.reader().read(root)
        if not (root / "harness.yaml").is_file() or not (root / self.folder).is_dir():
            self.logger.error("The project %s has no harness.yaml or no specifications folder.", root.name)
            raise SEImporterSpecsMissing(
                "The project has no harness.yaml or no specifications folder.",
                "Run hscaffold init and hscaffold spec init first.",
            )
        map_file = ImportMapFile(root)
        import_map = map_file.read(self.source)
        plan = ImportPlanner(root, self.folder).plan(reading, import_map)
        view = ImportView(self.console)
        view.preview(plan, import_map)
        if not plan.writes and plan.changes == import_map.changes:
            self.logger.info("Nothing to import from the %s project.", self.source.value)
            view.report([], [], plan)
            return ExitCode.SUCCESS
        approval = WriteApproval(self.console, self.assume_yes)
        answer = approval.confirm(self.QUESTION)
        if answer == ConfirmAnswer.UNATTENDED:
            self.logger.warning("Nothing written for the %s import: no terminal.", self.source.value)
            self.console.line(LineKind.WARNING, self.UNATTENDED.format(source=self.source.value))
            return ExitCode.FAILURE
        code = approval.settle(answer, self.COMMAND)
        if code is not None:
            return code
        creation = SpecPageCreation(self.roots, self.folder, console=self.console)
        requests = [SpecPageRequest(kind=str(item.kind), owner=item.owner, title=item.title) for item in plan.create]
        created: List[Tuple[str, str]] = creation.create_all(requests)
        aliases: Dict[str, str] = {entry.key: entry.value for entry in import_map.aliases}
        pages: Dict[str, str] = {entry.key: entry.value for entry in import_map.pages}
        known_paths = dict(pages)
        for item, (page_id, path) in zip(plan.create, created, strict=True):
            aliases[item.source_id] = page_id
            pages[page_id] = path
        alias_entries = [TextEntry(key=key, value=value) for key, value in aliases.items()]
        page_entries = [TextEntry(key=key, value=value) for key, value in pages.items()]
        current = ImportMap(source=self.source, aliases=alias_entries, pages=page_entries, changes=import_map.changes)
        map_file.write(current)
        for item, (_, path) in zip(plan.create, created, strict=True):
            self._fill(root / path, item)
        replaced: List[str] = []
        for item in plan.replace:
            page = import_map.page_of(item.source_id)
            path = known_paths[page] if page else ""
            answer = approval.confirm(self.REPLACE_QUESTION.format(path=path))
            if approval.settle(answer, self.COMMAND) is not None:
                self.logger.info("The page %s is left as it is.", path)
                continue
            stamp = datetime.now(UTC).strftime(self.STAMP_FORMAT)
            BackupFolder(root).save([path], stamp)
            self._fill(root / path, item)
            replaced.append(path)
        map_file.write(ImportMap(source=self.source, aliases=alias_entries, pages=page_entries, changes=plan.changes))
        code = SpecCheck(self.roots, folder=self.folder, console=self.console).check()
        self.logger.info("The specification check ended with exit code %s.", code)
        view.report(created, replaced, plan)
        self.logger.info("Imported %d pages and replaced %d.", len(created), len(replaced))
        return ExitCode.SUCCESS
