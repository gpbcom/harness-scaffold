from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional

# First-party imports
from hscaffold.core.file.text.digest.digest import ContentDigest
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.report import DriftReport


class DriftCheck:
    """Compare each managed file of one scope with its hash in the manifest.

    Attributes:
        root (Path): The scope's root folder.
        expected (Mapping[str, str]): Each managed file's path relative to ``root``, with ``/``, mapped to its hash.
        hasher (ContentDigest): The hasher of the files' content.
        logger (Logger): The logger of the class.

    Notes:
        - **The check writes nothing**: it creates, changes and deletes no file.
        - Only the files that are keys of ``expected`` are read, so the overrides folder is never read.
        - It opens no network connection and reads no credential or environment variable.
    """

    def __init__(
        self,
        root: Path,
        expected: Mapping[str, str],
        hasher: Optional[ContentDigest] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The scope's root folder.
            expected (Mapping[str, str]): The manifest's path-to-hash mapping.
            hasher (Optional[ContentDigest]): The hasher to use, or ``None`` for a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.root = root
        self.expected = expected
        self.hasher = hasher if hasher else ContentDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finding(self, path: str) -> Optional[DriftFinding]:
        """Compare one managed file with its expected hash.

        Args:
            path (str): The file's path relative to the root, with ``/``.

        Returns:
            Optional[DriftFinding]: The finding, or ``None`` when the file is unchanged.
        """
        file = self.root.joinpath(*path.split("/"))
        self.logger.debug("Checking %s.", path)
        if not file.exists():
            return DriftFinding(path=path, state=DriftState.MISSING)
        try:
            actual = self.hasher.of_file(file)
        except FileNotFoundError:
            return DriftFinding(path=path, state=DriftState.MISSING)
        except OSError as error:
            self.logger.warning("Cannot read %s: %s.", path, type(error).__name__)
            return DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__)
        if actual != self.expected[path]:
            return DriftFinding(path=path, state=DriftState.DRIFTED)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self) -> DriftReport:
        """Compare every managed file with its hash in the manifest.

        Returns:
            DriftReport: The files edited by hand, missing or unreadable, sorted by path.
        """
        findings: List[DriftFinding] = []
        for path in sorted(self.expected):
            finding = self._finding(path)
            if finding is not None:
                findings.append(finding)
        counts = {state: sum(1 for item in findings if item.state == state) for state in DriftState}
        self.logger.info(
            "Checked %d files: %d drifted, %d missing, %d unreadable.",
            len(self.expected),
            counts[DriftState.DRIFTED],
            counts[DriftState.MISSING],
            counts[DriftState.UNREADABLE],
        )
        return DriftReport(findings=findings)
