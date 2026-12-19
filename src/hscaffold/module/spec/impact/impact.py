from __future__ import annotations

# Standard library imports
import json
from difflib import get_close_matches
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind, SpecImpactFormat
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecIdUnknown
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.impact.page.page import PageCitations
from hscaffold.module.spec.impact.project.project import ProjectCitations
from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.spec.page.id.id import SpecIdAllocator
from hscaffold.module.spec.tree.tree import SpecTree


class SpecImpact(SpecFlow):
    """List what cites some IDs and print it, the flow behind ``hscaffold spec impact``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        ORDER (ClassVar[Tuple[SpecCitationKind, ...]]): The kinds, in the order of the list.
        CLOSEST_MAX (ClassVar[int]): The number of closest IDs named for an unknown one.
        WIDTH_COLS_MIN (ClassVar[int]): The width under which a line goes below its path.
        UNKNOWN_ACTION (ClassVar[str]): What to do when an ID is not allocated.
        warnings (List[str]): What the last ``citations`` could not read.
        logger (Logger): Logger instance.

    Notes:
        - The flow writes no file and asks nothing.
        - The unknown ID is refused before the project is walked.
    """

    COMMAND: ClassVar[str] = "spec impact"
    ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (
        SpecCitationKind.PAGE,
        SpecCitationKind.TICKET,
        SpecCitationKind.TASK,
        SpecCitationKind.TEST,
        SpecCitationKind.FILE,
    )
    CLOSEST_MAX: ClassVar[int] = 3
    WIDTH_COLS_MIN: ClassVar[int] = 80
    UNKNOWN_ACTION: ClassVar[str] = "Run the command again with an allocated ID."

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.warnings: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unknown_sentences(self, spec_id: str, allocated: Set[str]) -> str:
        """Build what is said of one ID that is not allocated.

        Args:
            spec_id (str): The ID.
            allocated (Set[str]): The IDs allocated.

        Returns:
            str: The two sentences, with the closest IDs or the note that none is allocated.
        """
        closest = get_close_matches(spec_id, sorted(allocated), n=self.CLOSEST_MAX, cutoff=0.0)
        self.logger.debug("Found %d IDs close to %s.", len(closest), spec_id)
        if not closest:
            return f"The ID {spec_id} is not allocated. No ID is allocated in {self.folder}."
        return f"The ID {spec_id} is not allocated. The closest IDs are {', '.join(closest)}."

    def _line(self, citation: SpecCitation, narrow: bool) -> List[str]:
        """Build the text lines of one citation.

        Args:
            citation (SpecCitation): The citation.
            narrow (bool): Whether the path goes alone on its line.

        Returns:
            List[str]: One line, or two when the terminal is narrow.
        """
        suffix = f" in {citation.task}" if citation.task is not None else ""
        rest = f"line {citation.line}  {citation.kind.value}  {', '.join(citation.ids)}{suffix}"
        self.logger.debug("Built the line of %s, narrow: %s.", citation.path, narrow)
        if narrow:
            return [citation.path, f"  {rest}"]
        return [f"{citation.path}  {rest}"]

    def _write_text(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation]) -> None:
        """Write the warnings, the header on a rich terminal and one line per citation.

        Args:
            spec_ids (Sequence[str]): The IDs asked.
            citations (Sequence[SpecCitation]): The citations, printed in that order.
        """
        for warning in self.warnings:
            self.console.line(LineKind.WARNING, warning)
        names = ", ".join(spec_ids)
        if not self.console.probe.is_plain():
            icon = self.console.theme.command_icon("spec")
            self.console.text(f"{icon} Impact of {names}  {len(citations)} citations", ThemeRole.ACCENT)
        if not citations:
            self.console.write(f"Nothing cites {names}.")
            return
        width = self.console.probe.width()
        narrow = width is not None and width < self.WIDTH_COLS_MIN
        self.logger.debug("Writing %d citations, narrow: %s.", len(citations), narrow)
        for citation in citations:
            for line in self._line(citation, narrow):
                self.console.write(line)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> SpecTree:
        """Read every page of the folder, with no progress line.

        Returns:
            SpecTree: The tree with every page added.

        Raises:
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
        """
        self.folder = self._normalised_folder(self.folder)
        base = self.root / self.folder
        if not base.is_dir():
            self.logger.error("The specifications folder %s does not exist.", self.folder)
            raise SESpecFolderMissing(
                f"Cannot list: {self.folder} does not exist, the folder of {SpecCheck.FOLDER_KEY}.",
                SpecCheck.MISSING_ACTION,
            )
        tree = SpecTree(base)
        paths = tree.paths()
        for path in paths:
            tree.add(path)
        self.logger.info("Read %d pages of %s.", len(paths), self.folder)
        return tree

    def allocated(self, tree: SpecTree) -> Set[str]:
        """Find the IDs allocated, a withdrawn one included.

        Args:
            tree (SpecTree): The tree read.

        Returns:
            Set[str]: The IDs the pages hold and those of every record ``ids.md`` below the folder.

        Raises:
            SESpecIdRecordUnreadable: When a record cannot be read.
        """
        found = set(tree.by_id)
        allocator = SpecIdAllocator()
        base = self.root / self.folder
        for record in sorted(base.rglob(SpecIdAllocator.RECORD_NAME)):
            found.update(allocator.recorded(record.parent))
        self.logger.debug("Found %d allocated IDs in %s.", len(found), self.folder)
        return found

    def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]:
        """Normalise the IDs asked and refuse those not allocated.

        Args:
            spec_ids (Sequence[str]): The IDs as asked.
            allocated (Set[str]): The IDs allocated.

        Returns:
            List[str]: The IDs stripped, in upper case, each once, in the order given.

        Raises:
            SESpecIdUnknown: When one or more are not allocated.
        """
        resolved: List[str] = []
        for spec_id in spec_ids:
            text = spec_id.strip().upper()
            if text not in resolved:
                resolved.append(text)
        unknown = [text for text in resolved if text not in allocated]
        if unknown:
            self.logger.error("%d asked IDs are not allocated.", len(unknown))
            raise SESpecIdUnknown(
                " ".join(self._unknown_sentences(text, allocated) for text in unknown),
                self.UNKNOWN_ACTION,
            )
        self.logger.debug("Resolved %d IDs.", len(resolved))
        return resolved

    def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]:
        """Find and sort what cites the IDs.

        Args:
            tree (SpecTree): The tree read.
            spec_ids (Sequence[str]): The IDs, resolved.

        Returns:
            List[SpecCitation]: The citations, sorted by kind, path, line then task.
        """
        search = IdSearch(spec_ids)
        found = PageCitations(self.root, search).of_tree(tree)
        project = ProjectCitations(self.root, self.folder, search)
        found.extend(project.of_project())
        self.warnings = list(project.warnings)
        found.sort(key=lambda item: (self.ORDER.index(item.kind), item.path, item.line, item.task or ""))
        self.logger.info("Found %d citations, with %d warnings.", len(found), len(self.warnings))
        return found

    def write_report(
        self,
        spec_ids: Sequence[str],
        citations: Sequence[SpecCitation],
        output_format: SpecImpactFormat,
    ) -> None:
        """Write the citations as text or JSON.

        Args:
            spec_ids (Sequence[str]): The IDs asked.
            citations (Sequence[SpecCitation]): The citations, printed in that order.
            output_format (SpecImpactFormat): The format of the report.

        Notes:
            - In the JSON format nothing but the array goes to stdout: the warnings are only in the log.
        """
        self.logger.info("Writing %d citations as %s.", len(citations), output_format.value)
        match output_format:
            case SpecImpactFormat.TEXT:
                self._write_text(spec_ids, citations)
            case SpecImpactFormat.JSON:
                items = [citation.model_dump(mode="json") for citation in citations]
                self.console.write(json.dumps(items, indent=2, ensure_ascii=True))

    def impact(
        self,
        spec_ids: Sequence[str],
        output_format: SpecImpactFormat = SpecImpactFormat.TEXT,
    ) -> ExitCode:
        """List what cites the IDs and print it.

        Args:
            spec_ids (Sequence[str]): The IDs asked.
            output_format (SpecImpactFormat): The format of the report.

        Returns:
            ExitCode: Always ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
            SESpecIdRecordUnreadable: When a record of IDs cannot be read.
            SESpecIdUnknown: When an ID is not allocated.
        """
        self._spec_config()
        tree = self.read()
        resolved = self.resolve(spec_ids, self.allocated(tree))
        found = self.citations(tree, resolved)
        self.write_report(resolved, found, output_format)
        self.logger.info("Listed %d citations of %s.", len(found), ", ".join(resolved))
        return ExitCode.SUCCESS
