from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.review.record.record import ReviewRecord


class ReviewRecordFile:
    """The ``tests-evidences/review-findings.json`` of a ticket, read and written (UC-F5-06).

    Attributes:
        FOLDER (ClassVar[str]): The evidence folder, in the ticket folder.
        FILE_NAME (ClassVar[str]): The name of the file.
        path (Path): The file.
        text_file (TextFile): The reader and writer of the text.
        logger (Logger): The logger of the file.

    Notes:
        - A missing or unparsable file counts as no open finding: ``read`` gives ``None``.
        - **No finding text is logged**, only paths and type names.
    """

    FOLDER: ClassVar[str] = "tests-evidences"
    FILE_NAME: ClassVar[str] = "review-findings.json"

    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the record file of a ticket.

        Args:
            folder (Path): The folder of the ticket.
            text_file (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.path = folder / self.FOLDER / self.FILE_NAME
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> Optional[ReviewRecord]:
        """Read the record.

        Returns:
            Optional[ReviewRecord]: The record, or ``None`` when the file is missing, unreadable, not JSON or refused.
        """
        if not self.path.is_file():
            self.logger.warning("%s is missing, so no finding is open.", self.path)
            return None
        try:
            return ReviewRecord.model_validate(json.loads(self.text_file.read(self.path)))
        except (SETextFileUnreadable, ValueError, ValidationError, SEInvalidModelException) as error:
            self.logger.warning("%s is unusable (%s), so no finding is open.", self.path, type(error).__name__)
            return None

    def write(self, record: ReviewRecord) -> None:
        """Write the record, creating the evidence folder.

        Args:
            record (ReviewRecord): The record to write.
        """
        data = record.model_dump(mode="json", by_alias=True)
        self.text_file.write(self.path, json.dumps(data, indent=2, ensure_ascii=False) + TextFile.LINE_END)
        self.logger.info("Wrote the review record of %s.", record.ticket)
