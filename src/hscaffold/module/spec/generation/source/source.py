from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.exception import (
    SEInterviewRecordConflicted,
    SEInterviewRecordMissing,
    SEInterviewRecordUnparsable,
)
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.generation.exception import SESpecGenerationRecordRefused


class GenerationSource:
    """The interview record that the specifications are generated from.

    Attributes:
        CONFIRM_ACTION (ClassVar[str]): The step that confirms a record.
        record_file (InterviewRecordFile): The reader of the record.
        logger (Logger): The logger of the source.

    Notes:
        - Only a confirmed record is read, and it is never written (BR-F11-06).
        - **No answer's text is ever logged**, only paths and statuses.
    """

    CONFIRM_ACTION: ClassVar[str] = "Review and confirm the interview record, then run the command again."

    def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the source of the record.

        Args:
            record_file (Optional[InterviewRecordFile]): The reader of the record, or ``None`` for a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.record_file = record_file if record_file else InterviewRecordFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> InterviewRecord:
        """Read the confirmed record, and never change its file.

        Args:
            path (Path): The record file.

        Returns:
            InterviewRecord: The confirmed record.

        Raises:
            SESpecGenerationRecordRefused: If the record is missing, conflicted, unparsable or not confirmed.
        """
        try:
            record = self.record_file.read(path)
        except (SEInterviewRecordMissing, SEInterviewRecordConflicted, SEInterviewRecordUnparsable) as error:
            self.logger.error("The interview record %s is refused: %s.", path, type(error).__name__)
            raise SESpecGenerationRecordRefused(
                f"Cannot generate the specifications from {path}. {error.cause}",
                error.action,
            ) from error
        if record.status != RecordStatus.CONFIRMED:
            self.logger.error("The interview record %s is %s.", path, record.status.value)
            raise SESpecGenerationRecordRefused(
                f"The interview record {path} is {record.status.value}, not confirmed.",
                self.CONFIRM_ACTION,
            )
        self.logger.info("Read the confirmed record %s.", path)
        return record
