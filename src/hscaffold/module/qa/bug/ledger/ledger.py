from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.module.qa.bug.exception import SEBugLedgerUnreadable, SEBugLedgerUnwritable


class BugLedger:
    """The ledger, one bug report per fingerprint in ``<qa.ledger-dir>/<fingerprint>.json`` (E-F8-04).

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a ledger file.
        folder (Path): The ledger folder.
        logger (Logger): The logger of the ledger.

    Notes:
        - Written only by the engine. The same report gives the same bytes on every system (NFR-REL-01).
        - **A refusal names the file and the error class, never a value.**
    """

    SUFFIX: ClassVar[str] = ".json"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the ledger.

        Args:
            folder (Path): The ledger folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load(self, path: Path) -> BugReport:
        """Read and validate one ledger file.

        Args:
            path (Path): The file.

        Returns:
            BugReport: The report.

        Raises:
            SEBugLedgerUnreadable: If the file cannot be read, is not JSON or is refused by ``BugReport``.
        """
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            report = BugReport.model_validate(document)
        except (OSError, ValueError, ValidationError, SEException) as error:
            self.logger.error("The ledger file %s is unreadable: %s.", path.name, type(error).__name__)
            raise SEBugLedgerUnreadable(
                f"Cannot read the ledger file {path.name} ({type(error).__name__}).",
                "Repair or delete the file, then run the command again.",
            ) from error
        self.logger.debug("Read the ledger file %s.", path.name)
        return report

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, fingerprint: str) -> Path:
        """Give the path of the file of a fingerprint.

        Args:
            fingerprint (str): The fingerprint.

        Returns:
            Path: The file in the ledger folder.
        """
        return self.folder / (fingerprint + self.SUFFIX)

    def dump(self, report: BugReport) -> bytes:
        """Serialise a report to its stable bytes.

        Args:
            report (BugReport): The report.

        Returns:
            bytes: The JSON with sorted keys, UTF-8, LF line ends and a final newline.
        """
        document = report.model_dump(mode="json", by_alias=True)
        text = json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        self.logger.debug("Dumped the report %s.", report.fingerprint)
        return text.encode("utf-8")

    def read(self, fingerprint: str) -> Optional[BugReport]:
        """Read the report of a fingerprint.

        Args:
            fingerprint (str): The fingerprint.

        Returns:
            Optional[BugReport]: The report, or ``None`` when no file exists.

        Raises:
            SEBugLedgerUnreadable: If the file cannot be read, is not JSON or is refused by ``BugReport``.
        """
        path = self.path(fingerprint)
        if not path.is_file():
            self.logger.debug("No ledger file for %s.", fingerprint)
            return None
        return self._load(path)

    def read_all(self) -> List[BugReport]:
        """Read every report of the ledger.

        Returns:
            List[BugReport]: The reports, sorted by fingerprint, empty when the folder is missing.

        Raises:
            SEBugLedgerUnreadable: If a file cannot be read, is not JSON or is refused by ``BugReport``.
        """
        if not self.folder.is_dir():
            self.logger.debug("The ledger folder %s is missing.", self.folder.name)
            return []
        reports = [self._load(path) for path in sorted(self.folder.glob("*" + self.SUFFIX))]
        self.logger.info("Read %d reports of the ledger.", len(reports))
        return sorted(reports, key=lambda report: report.fingerprint)

    def write(self, report: BugReport) -> Path:
        """Write the file of a report, leaving a file with the same bytes untouched.

        Args:
            report (BugReport): The report.

        Returns:
            Path: The path of the file.

        Raises:
            SEBugLedgerUnwritable: If the file cannot be written.
        """
        path = self.path(report.fingerprint)
        data = self.dump(report)
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The ledger file of %s is unchanged.", report.fingerprint)
                return path
            self.folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("The ledger file of %s cannot be written: %s.", report.fingerprint, type(error).__name__)
            raise SEBugLedgerUnwritable(
                f"Cannot write the ledger file of {report.fingerprint} ({type(error).__name__}).",
                "Check that the ledger folder can be written, then run the command again.",
            ) from error
        self.logger.info("Wrote the ledger file of %s.", report.fingerprint)
        return path
