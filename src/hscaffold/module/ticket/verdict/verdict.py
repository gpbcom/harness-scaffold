from __future__ import annotations

# Standard library imports
import json
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.model.module.ticket.verdict.page.page import VerdictPage
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.module.ticket.verdict.exception import (
    SEVerdictFileMissing,
    SEVerdictFileUnreadable,
    SEVerdictPageInvalid,
)
from hscaffold.module.ticket.verdict.fingerprint.fingerprint import CodeFingerprint


class VerdictFile:
    """The one verdict file of a ticket's done check, ``verdict.json`` in the ticket's run folder (REQ-T06-12).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the verdict file.
        FOLDER (ClassVar[str]): The folder of the run files, in the Git directory.
        PAGE_SIZE_ITEMS (ClassVar[int]): The default page size, in checks.
        TEMPORARY_PREFIX (ClassVar[str]): The start of the name of a temporary file.
        TEMPORARY_SUFFIX (ClassVar[str]): The end of the name of a temporary file.
        git_dir (Path): The common Git directory.
        ticket (str): The ticket of the verdict.
        root (Path): The checkout the code files are read from.
        logger (Logger): The logger of the file.

    Notes:
        - The file sits beside the journal ``state.json`` and is written through a temporary file and a rename.
        - A passed verdict is void once one byte of the code it judged changes. The file is left as it is (BR-F5-07).
        - Blockers come from the file only, never from printed output (REQ-T06-12).
        - **No content of the verdict is ever logged**, only paths, counts and type names.
    """

    FILE_NAME: ClassVar[str] = "verdict.json"
    FOLDER: ClassVar[str] = "hscaffold"
    PAGE_SIZE_ITEMS: ClassVar[int] = 20
    TEMPORARY_PREFIX: ClassVar[str] = ".verdict.json."
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(
        self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the file.

        Args:
            git_dir (Path): The common Git directory.
            ticket (str): The ticket of the verdict.
            root (Optional[Path]): The checkout the code files are read from, the parent of ``git_dir`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git_dir = git_dir
        self.ticket = ticket
        self.root = root if root is not None else git_dir.parent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_atomically(self, payload: bytes) -> None:
        """Write bytes to a temporary file of the folder, then rename it over the verdict.

        Args:
            payload (bytes): The bytes to write.

        Raises:
            SEVerdictFileUnreadable: If the folder or the file cannot be written.
        """
        target = self.path
        temporary: Optional[str] = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary = tempfile.mkstemp(
                dir=target.parent, prefix=self.TEMPORARY_PREFIX, suffix=self.TEMPORARY_SUFFIX
            )
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", target, type(error).__name__)
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            raise SEVerdictFileUnreadable(
                f"Cannot write the verdict {target}.",
                "Check that the folder can be created and that you may write to it.",
            ) from error

    def _blockers_of(self, check: VerdictCheck) -> List[FixBlocker]:
        """Give the blockers of one check.

        Args:
            check (VerdictCheck): The check.

        Returns:
            List[FixBlocker]: One per failure, or one for the check, none when it passed or was skipped.
        """
        if check.status not in (CheckStatus.FAILED, CheckStatus.TIMED_OUT):
            self.logger.debug("The check %s is %s, so it blocks nothing.", check.name, check.status.value)
            return []
        if check.failures:
            return [
                FixBlocker(source=check.name, check=check.name, file=item.file, line=item.line, text=item.message)
                for item in check.failures
            ]
        detail = check.reason or f"See {check.output}"
        text = f"The check {check.name} ended {check.status.value}. {detail}".strip()
        return [FixBlocker(source=check.name, check=check.name, text=text)]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Give the place of the verdict file.

        Returns:
            Path: ``verdict.json`` in the ticket's folder, beside ``state.json``.
        """
        return self.git_dir / self.FOLDER / self.ticket / self.FILE_NAME

    def exists(self) -> bool:
        """Tell whether the ticket has a verdict file.

        Returns:
            bool: ``True`` when ``verdict.json`` exists.
        """
        return self.path.exists()

    def write(self, record: VerdictRecord) -> Path:
        """Write the record as UTF-8 JSON through a temporary file and a rename.

        Args:
            record (VerdictRecord): The record to write.

        Returns:
            Path: The path written.

        Raises:
            SEVerdictFileUnreadable: If the folder or the file cannot be written.
        """
        payload = (
            json.dumps(record.model_dump(mode="json", by_alias=True), indent=2, ensure_ascii=False) + "\n"
        ).encode("utf-8")
        self._write_atomically(payload)
        self.logger.info("Wrote %s with %d checks, %d failing.", self.path, len(record.checks), len(record.failing))
        return self.path

    def changed(self, record: VerdictRecord) -> bool:
        """Tell whether the code the record judged has changed since.

        Args:
            record (VerdictRecord): The record.

        Returns:
            bool: ``True`` when the record has a fingerprint that its files no longer give.
        """
        return record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code

    def read(self) -> VerdictRecord:
        """Read and validate the verdict file.

        Returns:
            VerdictRecord: The record, not passed when it passed on code that has changed since.

        Raises:
            SEVerdictFileMissing: If the file does not exist.
            SEVerdictFileUnreadable: If the file is not UTF-8, not JSON or not a valid record.
        """
        path = self.path
        if not path.is_file():
            self.logger.error("There is no verdict at %s.", path)
            raise SEVerdictFileMissing(
                f"There is no verdict {path}.",
                f"Run the done check of {self.ticket} to write it.",
            )
        action = f"Run the done check of {self.ticket} again to write it."
        try:
            data: JsonValue = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEVerdictFileUnreadable(f"The verdict {path} cannot be read as UTF-8.", action) from error
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEVerdictFileUnreadable(f"The verdict {path} is not JSON, at line {error.lineno}.", action) from error
        try:
            record = VerdictRecord.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SEVerdictFileUnreadable(f"The verdict {path} is not a valid verdict.", action) from error
        self.logger.debug("Read %s with %d checks.", path, len(record.checks))
        if record.passed and self.changed(record):
            self.logger.info("The verdict %s is void: the code it judged in %s has changed.", path, self.root)
            return record.model_copy(update={"passed": False})
        return record

    def page(self, offset: int = 0, size_items: Optional[int] = None) -> VerdictPage:
        """Read one page of whole checks.

        Args:
            offset (int): The index of the first check.
            size_items (Optional[int]): The most checks to give, ``PAGE_SIZE_ITEMS`` when ``None``.

        Returns:
            VerdictPage: The checks from ``offset`` on, empty past the end (its offset is then the total).

        Raises:
            SEVerdictPageInvalid: If the offset is negative or the size below 1.
            SEVerdictFileMissing: If the file does not exist.
            SEVerdictFileUnreadable: If the file is invalid.
        """
        items = size_items if size_items is not None else self.PAGE_SIZE_ITEMS
        if offset < 0 or items < VerdictPage.SIZE_ITEMS_MIN:
            self.logger.error("Refused the page at offset %d with size %d.", offset, items)
            raise SEVerdictPageInvalid(
                f"Invalid page: offset {offset} and size {items}.",
                f"Use an offset of 0 or more and a size of {VerdictPage.SIZE_ITEMS_MIN} or more.",
            )
        record = self.read()
        selected = record.checks[offset : offset + items]
        total = len(record.checks)
        return VerdictPage(offset=min(offset, total), size_items=items, total=total, checks=selected)

    def pages(self, size_items: Optional[int] = None) -> List[VerdictPage]:
        """Read every page in order, following ``next_offset``.

        Args:
            size_items (Optional[int]): The most checks per page, ``PAGE_SIZE_ITEMS`` when ``None``.

        Returns:
            List[VerdictPage]: The pages.
        """
        pages: List[VerdictPage] = []
        offset: Optional[int] = 0
        while offset is not None:
            current = self.page(offset, size_items)
            pages.append(current)
            offset = current.next_offset
        self.logger.debug("Read %d pages of %s.", len(pages), self.path)
        return pages

    def blockers(self, size_items: Optional[int] = None) -> List[FixBlocker]:
        """Give the blockers of the failing checks, read page by page.

        Args:
            size_items (Optional[int]): The most checks per page, ``PAGE_SIZE_ITEMS`` when ``None``.

        Returns:
            List[FixBlocker]: The blockers, in the order of the file.
        """
        blockers: List[FixBlocker] = []
        for current in self.pages(size_items):
            for check in current.checks:
                blockers.extend(self._blockers_of(check))
        self.logger.debug("Found %d blockers in %s.", len(blockers), self.path)
        return blockers
