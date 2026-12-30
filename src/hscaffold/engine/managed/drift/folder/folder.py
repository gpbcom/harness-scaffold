from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Iterable, List, Optional, Sequence, Set

# First-party imports
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.report import DriftReport


class ToolFolder:
    """Name every file of an AI coding tool's folders that is neither managed, team-owned nor an exception.

    Attributes:
        UNMANAGED_DETAIL (ClassVar[str]): The detail of the finding of an unmanaged file.
        WAYS_OUT (ClassVar[str]): The two ways out of an unmanaged file, ``{path}`` being the file.
        root (Path): The scope's root folder.
        folders (Sequence[str]): The tool's folders relative to ``root``, with ``/``.
        managed (FrozenSet[str]): The manifest's paths relative to ``root``, with ``/``, team-owned ones included.
        exceptions (Sequence[str]): The paths relative to ``root`` that need no manifest entry.
        logger (Logger): The logger of the class.

    Notes:
        - **The check writes nothing**, and it does not follow symbolic links.
        - An exception ending with ``/`` covers every file below that folder, any other covers that exact file.
        - Nothing raises: a folder that cannot be listed is logged at ``WARNING`` and skipped.
    """

    UNMANAGED_DETAIL: ClassVar[str] = "neither managed, team-owned nor an exception"
    WAYS_OUT: ClassVar[str] = (
        "Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ "
        "when it changes a managed file."
    )

    def __init__(
        self,
        root: Path,
        folders: Sequence[str],
        managed: Iterable[str],
        exceptions: Sequence[str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The scope's root folder.
            folders (Sequence[str]): The tool's folders relative to ``root``, with ``/``.
            managed (Iterable[str]): The manifest's paths relative to ``root``, with ``/``.
            exceptions (Sequence[str]): The exception paths relative to ``root``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.root = root
        self.folders = folders
        self.managed = frozenset(managed)
        self.exceptions = exceptions
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_exception(self, path: str) -> bool:
        """Tell whether an exception covers one path.

        Args:
            path (str): The path relative to the root, with ``/``.

        Returns:
            bool: ``True`` when the path is an exact exception or below a folder exception.
        """
        return any(path.startswith(item) if item.endswith("/") else path == item for item in self.exceptions)

    def _on_error(self, error: OSError) -> None:
        """Log a folder that cannot be listed.

        Args:
            error (OSError): The error of the walk.
        """
        self.logger.warning("Cannot list %s: %s.", error.filename, type(error).__name__)

    def _files(self, folder: str) -> List[str]:
        """List the regular files below one folder, without following symbolic links.

        Args:
            folder (str): The folder relative to the root, with ``/``.

        Returns:
            List[str]: The files' paths relative to the root, with ``/``.
        """
        top = self.root.joinpath(*folder.split("/"))
        found: List[str] = []
        if top.is_symlink() or not top.is_dir():
            self.logger.debug("Skipping %s: not a folder.", folder)
            return found
        for current, _, names in os.walk(top, onerror=self._on_error, followlinks=False):
            for name in names:
                file = Path(current) / name
                if file.is_file() and not file.is_symlink():
                    found.append(file.relative_to(self.root).as_posix())
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def fix(self, path: str) -> str:
        """Name the ways out of one unmanaged file.

        Args:
            path (str): The path relative to the root, with ``/``.

        Returns:
            str: ``WAYS_OUT`` for this path.
        """
        return ToolFolder.WAYS_OUT.format(path=path)

    def unmanaged(self) -> List[str]:
        """List the files that are neither managed nor an exception.

        Returns:
            List[str]: The paths relative to the root, with ``/``, sorted.
        """
        checked = 0
        result: Set[str] = set()
        for folder in self.folders:
            for path in self._files(folder):
                checked += 1
                if path not in self.managed and not self._is_exception(path):
                    result.add(path)
        self.logger.info("Checked %d files: %d unmanaged.", checked, len(result))
        return sorted(result)

    def report(self) -> DriftReport:
        """Report every unmanaged file as a drift finding.

        Returns:
            DriftReport: One ``DRIFTED`` finding per unmanaged file.
        """
        findings = [
            DriftFinding(path=path, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL)
            for path in self.unmanaged()
        ]
        self.logger.debug("Reporting %d findings.", len(findings))
        return DriftReport(findings=findings)
