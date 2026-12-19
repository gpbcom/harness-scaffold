from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path, PurePath
from typing import ClassVar, FrozenSet, List, Optional

# First-party imports
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap


class ProjectTree:
    """The files of a project, listed by name, and the parts of it that could not be read.

    Attributes:
        SKIPPED (ClassVar[FrozenSet[str]]): The names of the folders the walk never enters.
        root (Path): The resolved root of the project.
        gaps (List[ScanGap]): The parts that could not be read, with no duplicate.
        listed (List[str]): The relative POSIX paths of the files, sorted, once walked.
        walked (bool): Whether the walk has happened.
        logger (Logger): The logger of the tree.

    Notes:
        - The walk happens once and never follows a link.
        - **No content is kept or logged**: a file is opened to read one byte, to check that it can be read.
    """

    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({".git", ".venv", "__pycache__", "node_modules", "venv"})

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the tree of a project.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): The logger of the tree.
        """
        self.root = Path(root).resolve()
        self.gaps: List[ScanGap] = []
        self.listed: List[str] = []
        self.walked = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, error: OSError) -> str:
        """Give the short sentence that says why an error stopped a read.

        Args:
            error (OSError): The error.

        Returns:
            str: The reason.
        """
        if isinstance(error, PermissionError):
            return "Permission denied."
        self.logger.warning("A read failed with %s.", type(error).__name__)
        return f"Cannot be read ({type(error).__name__})."

    def _gap(self, subject: str, reason: str) -> None:
        """Add one gap of kind not read, unless it is already listed.

        Args:
            subject (str): The relative POSIX path.
            reason (str): Why it could not be read.
        """
        for gap in self.gaps:
            if gap.subject == subject and gap.reason == reason:
                return
        self.gaps.append(ScanGap(kind=GapKind.NOT_READ, part=ScanPart.FILE, subject=subject, reason=reason))
        self.logger.debug("Could not read a path of the project: %s", reason)

    def _on_error(self, error: OSError) -> None:
        """Turn the error of a folder the walk could not read into a gap.

        Args:
            error (OSError): The error ``os.walk`` reports.
        """
        self.logger.debug("A folder could not be listed: %s.", type(error).__name__)
        subject = self.relative(Path(str(error.filename))) if error.filename else None
        self._gap(subject if subject else ".", self._reason(error))

    def _link_problem(self, path: Path) -> Optional[str]:
        """Say what is wrong with a link, if anything.

        Args:
            path (Path): A path met by the walk.

        Returns:
            Optional[str]: The reason, or ``None`` when the path is no link or the link is fine.
        """
        if not path.is_symlink():
            return None
        self.logger.debug("Checking a link.")
        try:
            target = path.resolve(strict=True)
        except (OSError, RuntimeError):
            return "Broken link."
        if self.relative(target) is None:
            return "Link outside the project."
        return None

    def _walk(self) -> None:
        """Walk the project once and keep its files."""
        found: List[str] = []
        for folder, dirs, names in os.walk(self.root, followlinks=False, onerror=self._on_error):
            dirs[:] = [name for name in dirs if name not in self.SKIPPED]
            here = Path(folder)
            for name in list(dirs):
                if (here / name).is_symlink():
                    problem = self._link_problem(here / name)
                    if problem:
                        self._gap(str(self.relative(here / name)), problem)
                    dirs.remove(name)
            for name in names:
                path = here / name
                problem = self._link_problem(path)
                if problem:
                    self._gap(str(self.relative(path)), problem)
                    continue
                found.append(str(self.relative(path)))
                if not os.access(path, os.R_OK):
                    self._gap(str(self.relative(path)), "Permission denied.")
        self.listed = sorted(found)
        self.walked = True
        self.logger.info("Listed %d files and %d gaps.", len(self.listed), len(self.gaps))

    def _readable(self, relative: str) -> bool:
        """Open a file, read one byte and forget it.

        Args:
            relative (str): The relative POSIX path of the file.

        Returns:
            bool: Whether the file can be read.
        """
        self.logger.debug("Checking that a file can be read.")
        try:
            with open(self.root / relative, "rb") as handle:
                handle.read(1)
        except OSError as error:
            self._gap(relative, self._reason(error))
            return False
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self) -> List[str]:
        """List every file below the root.

        Returns:
            List[str]: The relative POSIX paths, sorted.
        """
        if not self.walked:
            self._walk()
        self.logger.debug("Answering from the %d files listed.", len(self.listed))
        return list(self.listed)

    def relative(self, path: Path) -> Optional[str]:
        """Give the path relative to the root.

        Args:
            path (Path): A path.

        Returns:
            Optional[str]: The relative POSIX path, ``.`` for the root, or ``None`` outside it.
        """
        absolute = Path(os.path.abspath(path))
        try:
            return PurePath(absolute.relative_to(self.root)).as_posix()
        except ValueError:
            self.logger.debug("A path is outside the project.")
            return None

    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]:
        """Describe a file or a folder of the project.

        Args:
            path (Path): The file or folder.
            found_by (Optional[str]): The registered name of the adapter that named it.

        Returns:
            Optional[FileFinding]: The finding, or ``None`` when the path is missing, empty, outside the root or
                cannot be read.
        """
        relative = self.relative(path)
        if relative is None or relative == ".":
            self.logger.debug("No finding for a path outside the project or for its root.")
            return None
        known = self.files()
        if relative in known:
            if not self._readable(relative):
                return None
            return FileFinding(path=relative, file_count=1, found_by=found_by)
        prefix = f"{relative}/"
        count = sum(1 for name in known if name.startswith(prefix))
        if count == 0:
            self.logger.debug("No finding for a missing or empty path.")
            return None
        return FileFinding(path=prefix, file_count=count, found_by=found_by)
