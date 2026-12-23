from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.model.module.ticket.approval.record.exception import SEInvalidApprovalRecordException
from hscaffold.model.module.ticket.approval.record.record import ApprovalRecord
from hscaffold.module.ticket.approval.exception import SEApprovalUnreadable, SEApprovalUnwritable


class ApprovalFile:
    """Read and append the approval records of a folder, an append-only JSON list (E-F9-04, BR-F9-03).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file in the folder.
        READ_ACTION (ClassVar[str]): The action an unreadable file suggests.
        WRITE_ACTION (ClassVar[str]): The action an unwritable file suggests.
        path (Path): The file of the records.
        logger (Logger): The logger of the file.

    Notes:
        - A record is never changed or removed: a second approval is a second record.
        - **No record value is logged**, only the path and counts.
    """

    FILE_NAME: ClassVar[str] = "approvals.json"
    READ_ACTION: ClassVar[str] = "Fix or remove the file, then approve again."
    WRITE_ACTION: ClassVar[str] = "Make the folder writable, then approve again."

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the file of a folder.

        Args:
            folder (Path): The folder that holds, or will hold, ``approvals.json``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.path = folder / self.FILE_NAME
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> List[ApprovalRecord]:
        """Read the records in file order.

        Returns:
            List[ApprovalRecord]: The records, empty when the file does not exist.

        Raises:
            SEApprovalUnreadable: If the file is not UTF-8 JSON, not a list, or holds a refused item.
        """
        if not self.path.exists():
            self.logger.debug("No approvals file at %s.", self.path)
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            cause = f"The file {self.path} cannot be read as JSON."
            self.logger.error("%s", cause)
            raise SEApprovalUnreadable(cause, self.READ_ACTION) from error
        if not isinstance(data, list):
            cause = f"The file {self.path} does not hold a JSON list."
            self.logger.error("%s", cause)
            raise SEApprovalUnreadable(cause, self.READ_ACTION)
        records: List[ApprovalRecord] = []
        for index, item in enumerate(data):
            try:
                records.append(ApprovalRecord.model_validate(item))
            except (ValueError, SEInvalidApprovalRecordException) as error:
                cause = f"The item {index} of the file {self.path} is not a valid record."
                self.logger.error("%s", cause)
                raise SEApprovalUnreadable(cause, self.READ_ACTION) from error
        self.logger.debug("Read %d records from %s.", len(records), self.path)
        return records

    def append(self, record: ApprovalRecord) -> None:
        """Add one record at the end of the file, keeping the earlier ones.

        Args:
            record (ApprovalRecord): The record to add.

        Raises:
            SEApprovalUnreadable: If the file holds anything this class refuses, nothing is written.
            SEApprovalUnwritable: If the file cannot be written.
        """
        records = self.read()
        records.append(record)
        text = json.dumps([item.model_dump(mode="json", by_alias=True) for item in records], indent=2) + "\n"
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(text, encoding="utf-8")
        except OSError as error:
            cause = f"The file {self.path} cannot be written ({type(error).__name__})."
            self.logger.error("%s", cause)
            raise SEApprovalUnwritable(cause, self.WRITE_ACTION) from error
        self.logger.info("Wrote %d records to %s.", len(records), self.path)

    def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]:
        """Return the records of one kind, subject and hash, in file order.

        Args:
            kind (ApprovalKind): The kind of approval.
            subject (str): The subject, such as a ticket ID.
            subject_hash (str): The hash the approval covers.

        Returns:
            List[ApprovalRecord]: The matching records.

        Raises:
            SEApprovalUnreadable: If the file cannot be read.
        """
        found = [
            record
            for record in self.read()
            if record.kind == kind and record.subject == subject and record.subject_hash == subject_hash
        ]
        self.logger.debug("Found %d records covering %s in %s.", len(found), subject, self.path)
        return found
