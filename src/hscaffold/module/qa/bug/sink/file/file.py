from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.module.qa.bug.exception import SEBugLedgerUnwritable, SEBugSinkUnwritable
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.sink import BugSink


class FileBugSink(BugSink):
    """The file sink, a folder of Markdown and JSON files in the run folder (UC-F8-05).

    Attributes:
        KIND (ClassVar[SinkKind]): ``SinkKind.FILE``.
        DISPLAY_NAME (ClassVar[str]): The name the report shows.
        FOLDER (ClassVar[str]): The name of the sink folder in the run folder.
        folder (Path): The sink folder.
        logger (Logger): The logger of the sink.
    """

    KIND: ClassVar[SinkKind] = SinkKind.FILE
    DISPLAY_NAME: ClassVar[str] = "file sink"
    FOLDER: ClassVar[str] = "sink"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the sink.

        Args:
            folder (Path): The sink folder, ``<run folder>/sink``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, path: Path, data: bytes) -> None:
        """Write a file, leaving a file with the same bytes untouched.

        Args:
            path (Path): The file.
            data (bytes): The bytes to write.
        """
        if path.is_file() and path.read_bytes() == data:
            self.logger.debug("The sink file %s is unchanged.", path.name)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> str:
        """Give the name the report shows.

        Returns:
            str: ``DISPLAY_NAME``.
        """
        return self.DISPLAY_NAME

    async def check(self) -> None:
        """Check the sink, which has nothing to check."""

    async def closed(self, remote: str) -> bool:
        """Tell whether an item is closed, which a file never is.

        Args:
            remote (str): The reference of the item.

        Returns:
            bool: Always ``False``.
        """
        return False

    async def file(
        self, report: BugReport, title: str, body: str, labels: List[str], attachments: Mapping[str, str]
    ) -> str:
        """Write the Markdown file, the JSON file and the attachments of one finding.

        Args:
            report (BugReport): The report of the finding.
            title (str): The redacted title.
            body (str): The redacted body.
            labels (List[str]): The labels, not written.
            attachments (Mapping[str, str]): The redacted text of each attachment, by file name.

        Returns:
            str: The reference, ``sink/<fingerprint>.md``.

        Raises:
            SEBugSinkUnwritable: If a file cannot be written.
        """
        fingerprint = report.fingerprint
        try:
            self._write(self.folder / (fingerprint + ".md"), f"# {title}\n\n{body}\n".encode())
            BugLedger(self.folder).write(report)
            for name, text in attachments.items():
                self._write(self.folder / fingerprint / name, text.encode())
        except (OSError, SEBugLedgerUnwritable) as error:
            self.logger.error("The sink files of %s cannot be written: %s.", fingerprint, type(error).__name__)
            raise SEBugSinkUnwritable(
                f"Cannot write the sink files of {fingerprint} ({type(error).__name__}).",
                "Check that the run folder can be written, then run the command again.",
            ) from error
        self.logger.info("Wrote the sink files of %s with %d attachments.", fingerprint, len(attachments))
        return self.FOLDER + "/" + fingerprint + ".md"
