"""Find the mock-ups and screenshots that no declared screen state calls for."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding


class OrphanFinder:
    """List the orphaned mock-ups and screenshots of a project as notes (UC-F10-05, step 6).

    Attributes:
        root (Path): The root folder of the project.
        logger (Logger): The logger of this class.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Keep the root of the project.

        Args:
            root (Path): The root folder of the project.
            logger (Optional[Logger]): The logger to use, or ``None`` for this module's own.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _drawings(self, folder: str, pattern: str) -> List[str]:
        """List the files of a folder that match a pattern, leaving out those whose name starts with a dot.

        Args:
            folder (str): The folder, relative to the root.
            pattern (str): The glob pattern below the folder.

        Returns:
            List[str]: The relative posix paths, none when the folder is missing.

        Notes:
            - The suffix is compared again, as some systems match a pattern whatever the case.
        """
        suffix = Path(pattern).suffix
        paths = [
            path.relative_to(self.root).as_posix()
            for path in (self.root / folder).glob(pattern)
            if path.is_file() and path.suffix == suffix and not path.name.startswith(".")
        ]
        self.logger.debug("Found %d files matching %s in %s.", len(paths), pattern, folder)
        return paths

    def _note(self, check: FreshnessCheck, path: str, message: str) -> FreshnessFinding:
        """Make the note about one orphaned file.

        Args:
            check (FreshnessCheck): The check that found the file.
            path (str): The relative posix path of the file.
            message (str): The finding in words.

        Returns:
            FreshnessFinding: The note.
        """
        self.logger.debug("Orphaned file: %s.", path)
        return FreshnessFinding(
            status=FreshnessStatus.NOTE,
            check=check,
            problem=FreshnessProblem.ORPHANED,
            path=path,
            message=message,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]:
        """List the mock-ups and screenshots that no declared state calls for.

        Args:
            mockups (str): The mock-ups folder, relative to the root, with ``/`` separators.
            screenshots (str): The screenshots folder, relative to the root, with ``/`` separators.
            expected (Sequence[str]): The relative posix paths of every mock-up and screenshot called for.

        Returns:
            List[FreshnessFinding]: One note per orphaned file, sorted by path.
        """
        called_for = set(expected)
        findings = [
            self._note(FreshnessCheck.MOCKUP, path, f"The mock-up {path} matches no declared screen, state or device.")
            for path in self._drawings(mockups, "*/states/**/*.html")
            if path not in called_for
        ]
        findings += [
            self._note(
                FreshnessCheck.SCREENSHOT,
                path,
                f"The screenshot {path} matches no declared screen, state, device or theme.",
            )
            for path in self._drawings(screenshots, "**/*.png")
            if path not in called_for
        ]
        self.logger.info("Found %d orphaned mock-ups and screenshots.", len(findings))
        return sorted(findings, key=lambda finding: str(finding.path))
