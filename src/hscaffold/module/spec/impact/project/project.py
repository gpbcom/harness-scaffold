from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.plan.plan import PlanCitations
from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class ProjectCitations:
    """The tickets, plan tasks, tests and other files of a project that cite the asked IDs.

    Attributes:
        SKIPPED_FOLDERS (ClassVar[FrozenSet[str]]): The folder names never entered, at any depth.
        SKIPPED_PATHS (ClassVar[Tuple[str, ...]]): The paths from the root never entered.
        TEST_FOLDERS (ClassVar[FrozenSet[str]]): The folder names that make a file a test.
        TEST_NAME (ClassVar[str]): The pattern of the file names of a test.
        PAGE_SUFFIX (ClassVar[str]): The suffix of a specification page.
        HEAD_BYTES (ClassVar[int]): The bytes read first, where a null byte makes the file binary.
        root (Path): The project root.
        folder (str): The specifications folder, relative to the root, with ``/``.
        search (IdSearch): The search of the asked IDs.
        plan (PlanCitations): The reader of the tasks of a plan.
        warnings (List[str]): What could not be read, sorted, filled by ``of_project``.
        logger (Logger): The logger of the class.

    Notes:
        - The walk starts no process and writes nothing.
        - **The text of a file is never logged**, only its path.
    """

    SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset(
        {
            ".git",
            ".hg",
            ".svn",
            ".venv",
            "venv",
            "node_modules",
            "__pycache__",
            ".mypy_cache",
            ".pytest_cache",
            ".ruff_cache",
            ".tox",
            ".nox",
            "dist",
            "build",
        }
    )
    SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (".hscaffold/backups",)
    TEST_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"tests", "test", "__tests__", "e2e"})
    TEST_NAME: ClassVar[str] = r"^(?:test_.+|.+[._-]test|.+\.spec)\.[^.]+$"
    PAGE_SUFFIX: ClassVar[str] = ".md"
    HEAD_BYTES: ClassVar[int] = 8192

    def __init__(
        self,
        root: Path,
        folder: str,
        search: IdSearch,
        plan: Optional[PlanCitations] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the citations of a project.

        Args:
            root (Path): The project root.
            folder (str): The specifications folder, relative to the root, with ``/``.
            search (IdSearch): The search of the asked IDs.
            plan (Optional[PlanCitations]): The reader of plans. Defaults to one on the same search.
            logger (Optional[Logger]): The logger to use. Defaults to the logger of the module.
        """
        self.root = root
        self.folder = folder.strip("/")
        self.search = search
        self.plan = plan if plan else PlanCitations(search)
        self.warnings: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: str) -> str:
        """Make a path relative to the root, with ``/``.

        Args:
            path (str): The path, absolute or from the working folder.

        Returns:
            str: The relative path, or ``.`` for the root.
        """
        relative = Path(os.path.relpath(path, self.root)).as_posix()
        self.logger.debug("Made a relative path of %s.", relative)
        return relative

    def _warn(self, message: str) -> None:
        """Add a warning and log it.

        Args:
            message (str): The warning.
        """
        self.warnings.append(message)
        self.logger.warning("%s", message)

    def _on_error(self, error: OSError) -> None:
        """Add the warning of a folder the system refuses.

        Args:
            error (OSError): The error of the walk.
        """
        relative = self._relative(str(error.filename)) if error.filename else "."
        self.logger.debug("The system refused the folder %s.", relative)
        self._warn(f"Cannot read {relative}. Its citations are not listed.")

    def _is_skipped_path(self, relative: str) -> bool:
        """Tell whether a folder is below a skipped path.

        Args:
            relative (str): The folder, relative to the root.

        Returns:
            bool: ``True`` when it is a skipped path or below one.
        """
        return any(relative == path or relative.startswith(path + "/") for path in self.SKIPPED_PATHS)

    def _is_page(self, relative: str) -> bool:
        """Tell whether a file is a specification page.

        Args:
            relative (str): The file, relative to the root.

        Returns:
            bool: ``True`` for a ``.md`` file below the specifications folder.
        """
        return relative.endswith(self.PAGE_SUFFIX) and relative.startswith(self.folder + "/")

    def _ticket_parts(self, relative: str) -> Optional[Tuple[str, ...]]:
        """Split the path of a file below a ticket folder.

        Args:
            relative (str): The file, relative to the root.

        Returns:
            Optional[Tuple[str, ...]]: The parts of the path, or ``None`` when it is no file of a ticket.
        """
        parts = tuple(relative.split("/"))
        tickets = tuple(TicketFlow.TICKETS_FOLDER.split("/"))
        if len(parts) > len(tickets) + 1 and parts[: len(tickets)] == tickets:
            return parts
        self.logger.debug("%s is no file of a ticket.", relative)
        return None

    def _prune(self, dirpath: str, dirnames: List[str], filenames: List[str]) -> None:
        """Remove from the list of a walk the folders that are never entered.

        Args:
            dirpath (str): The folder walked.
            dirnames (List[str]): Its sub-folders, changed in place.
            filenames (List[str]): Its files.
        """
        here = self._relative(dirpath)
        if here != "." and (".git" in dirnames or ".git" in filenames):
            self.logger.debug("Skipped the checkout of %s.", here)
            dirnames[:] = []
            return
        kept: List[str] = []
        for name in dirnames:
            child = name if here == "." else f"{here}/{name}"
            if name in self.SKIPPED_FOLDERS or self._is_skipped_path(child):
                self.logger.debug("Skipped the folder %s.", child)
                continue
            kept.append(name)
        dirnames[:] = kept

    def _read(self, path: str, relative: str, ticket: bool) -> Optional[str]:
        """Read a text file once, in binary.

        Args:
            path (str): The file.
            relative (str): The file, relative to the root.
            ticket (bool): Whether the file is below a ticket folder.

        Returns:
            Optional[str]: The text with newline line ends, or ``None`` when the file is skipped.
        """
        try:
            with open(path, "rb") as handle:
                head = handle.read(self.HEAD_BYTES)
                if b"\x00" in head:
                    self.logger.debug("Skipped the binary file %s.", relative)
                    return None
                data = head + handle.read()
        except OSError:
            self._warn(f"Cannot read {relative}. Its citations are not listed.")
            return None
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            if ticket and relative.endswith(self.PAGE_SUFFIX):
                self._warn(f"Cannot read {relative}. Its citations are not listed.")
            else:
                self.logger.debug("Skipped the file %s that is not UTF-8.", relative)
            return None
        return text.replace("\r\n", "\n")

    def _of_file(self, path: str, relative: str) -> List[SpecCitation]:
        """List the citations of one file.

        Args:
            path (str): The file.
            relative (str): The file, relative to the root.

        Returns:
            List[SpecCitation]: One citation per line that holds an asked ID.
        """
        parts = self._ticket_parts(relative)
        text = self._read(path, relative, parts is not None)
        if text is None or not re.search(self.search.pattern, text):
            return []
        depth = len(TicketFlow.TICKETS_FOLDER.split("/")) + 2
        if parts is not None and len(parts) == depth and parts[-1] == TicketPlanFile.FILE_NAME:
            tasks = self.plan.of_plan(relative, text)
            if tasks is not None:
                return tasks
            self._warn(f"Cannot read the tasks of {relative}. Its lines are listed as the ticket's.")
        kind = self.kind_of(relative)
        self.logger.debug("Read %s as %s.", relative, kind.value)
        return [SpecCitation(kind=kind, path=relative, line=line, ids=ids) for line, ids in self.search.in_text(text)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind_of(self, relative: str) -> SpecCitationKind:
        """Give the kind of a file from its path.

        Args:
            relative (str): The file, relative to the root, with ``/``.

        Returns:
            SpecCitationKind: ``TICKET``, ``TEST`` or ``FILE``.
        """
        if self._ticket_parts(relative) is not None:
            self.logger.debug("%s is a file of a ticket.", relative)
            return SpecCitationKind.TICKET
        parts = relative.split("/")
        if any(part in self.TEST_FOLDERS for part in parts[:-1]) or re.match(self.TEST_NAME, parts[-1]):
            return SpecCitationKind.TEST
        return SpecCitationKind.FILE

    def of_project(self) -> List[SpecCitation]:
        """Walk the project once and list the lines that cite an asked ID.

        Returns:
            List[SpecCitation]: One citation per line of a text file that holds an asked ID, in no set order.

        Notes:
            - A plan gives the citations of its tasks. Its warnings are in ``warnings``, sorted.
        """
        self.warnings = []
        citations: List[SpecCitation] = []
        for dirpath, dirnames, filenames in os.walk(self.root, onerror=self._on_error, followlinks=False):
            self._prune(dirpath, dirnames, filenames)
            if self._relative(dirpath) != "." and (".git" in filenames or Path(dirpath, ".git").exists()):
                continue
            for name in filenames:
                path = os.path.join(dirpath, name)
                relative = self._relative(path)
                if os.path.islink(path) or self._is_page(relative):
                    self.logger.debug("Skipped %s.", relative)
                    continue
                citations.extend(self._of_file(path, relative))
        self.warnings.sort()
        self.logger.info("Found %d citations in the project, with %d warnings.", len(citations), len(self.warnings))
        return citations
