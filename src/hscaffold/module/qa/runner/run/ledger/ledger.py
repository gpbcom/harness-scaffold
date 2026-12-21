from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.file.lock.exception import SELockError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.model.module.qa.runner.run.input.exception import SEInvalidRunInputException
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.exception import SEInvalidRunRecordException
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.module.qa.runner.exception import SEQaRunnerLedgerUnreadable
from hscaffold.module.qa.runner.run.key.key import RunKey


class RunLedger:
    """The store of the run records under a runs folder, and the claim of a run.

    Attributes:
        RECORD_FILE (ClassVar[str]): The name of the record file of a run.
        LOCK_FILE (ClassVar[str]): The name of the lock file, in the runs folder.
        LOCK_TIMEOUT_S (ClassVar[float]): Seconds to wait for the lock.
        runs (Path): The runs folder.
        logger (Logger): The logger of the ledger.
    """

    RECORD_FILE: ClassVar[str] = "run.json"
    LOCK_FILE: ClassVar[str] = ".ledger.lock"
    LOCK_TIMEOUT_S: ClassVar[float] = 10.0

    def __init__(self, runs: Path, logger: Optional[Logger] = None) -> None:
        """Create the ledger, and its folder when it is missing.

        Args:
            runs (Path): The runs folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.runs = runs
        self.logger = logger if logger else getLogger(__name__)
        self.runs.mkdir(parents=True, exist_ok=True)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, message: str, error: BaseException) -> SEQaRunnerLedgerUnreadable:
        """Build the exception of an unreadable ledger.

        Args:
            message (str): What failed.
            error (BaseException): The cause, kept for the caller's ``from``.

        Returns:
            SEQaRunnerLedgerUnreadable: The exception to raise.
        """
        self.logger.debug("Building the ledger exception for %s.", type(error).__name__)
        return SEQaRunnerLedgerUnreadable(message, "Check the runs folder and its run.json files.")

    def _read(self, path: Path) -> RunRecord:
        """Read one record file.

        Args:
            path (Path): The ``run.json`` file.

        Returns:
            RunRecord: The validated record.

        Raises:
            SEQaRunnerLedgerUnreadable: When the file cannot be read or parsed, or the model refuses it.
        """
        try:
            return RunRecord.model_validate(json.loads(TextFile().read(path)))
        except (
            SETextFileUnreadable,
            ValueError,
            ValidationError,
            SEInvalidRunRecordException,
            SEInvalidRunInputException,
        ) as error:
            self.logger.error("Cannot read the run record %s: %s.", path, type(error).__name__)
            raise self._unreadable(f"Cannot read the run record {path}.", error) from error

    def _next(self, run_input: RunInput, degraded: bool, attempt: int) -> RunRecord:
        """Write a running record.

        Args:
            run_input (RunInput): The inputs of the run.
            degraded (bool): True for a run without a test-environment contract.
            attempt (int): The number of the attempt.

        Returns:
            RunRecord: The record written.
        """
        key = RunKey()
        record = RunRecord(
            run_id=key.run_id(run_input, attempt),
            run_key=key.compute(run_input),
            run_input=run_input,
            attempt=attempt,
            status=RunStatus.RUNNING,
            degraded=degraded,
        )
        self.write(record)
        self.logger.info("Claimed the run %s.", record.run_id)
        return record

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, record: RunRecord) -> Path:
        """Give the folder of a run.

        Args:
            record (RunRecord): The record of the run.

        Returns:
            Path: The runs folder joined to the run ID.
        """
        return self.runs / record.run_id

    def latest(self, run_key: str) -> Optional[RunRecord]:
        """Find the record of the highest attempt of a run key.

        Args:
            run_key (str): The key of the run.

        Returns:
            Optional[RunRecord]: The record, or ``None`` when the key has none.

        Raises:
            SEQaRunnerLedgerUnreadable: When a record cannot be read.
        """
        found: Optional[RunRecord] = None
        for path in sorted(self.runs.glob(f"*/{self.RECORD_FILE}")):
            record = self._read(path)
            if record.run_key == run_key and (found is None or record.attempt > found.attempt):
                found = record
        self.logger.debug("The latest record of %s is %s.", run_key, found.run_id if found else None)
        return found

    def write(self, record: RunRecord) -> Path:
        """Write a record atomically.

        Args:
            record (RunRecord): The record to write.

        Returns:
            Path: The record file.

        Raises:
            SEQaRunnerLedgerUnreadable: When the file cannot be written.
        """
        path = self.folder(record) / self.RECORD_FILE
        text = json.dumps(record.model_dump(mode="json", by_alias=True), sort_keys=True, indent=2) + "\n"
        try:
            TextFile().replace_text(path, text)
        except SETextFileUnwritable as error:
            self.logger.error("Cannot write the run record %s: %s.", path, type(error).__name__)
            raise self._unreadable(f"Cannot write the run record {path}.", error) from error
        return path

    def claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]:
        """Claim a run for its inputs, under the lock of the ledger.

        Args:
            run_input (RunInput): The inputs of the run.
            degraded (bool): True for a run without a test-environment contract.
            force (bool): True to run a completed run again.

        Returns:
            Optional[RunRecord]: The new running record, or ``None`` when the run is running or completed.

        Raises:
            SEQaRunnerLedgerUnreadable: When a record cannot be read or written, or the lock times out.
        """
        lock = FileLock(self.runs / self.LOCK_FILE)
        try:
            lock.acquire(self.LOCK_TIMEOUT_S)
        except SELockError as error:
            self.logger.error("The ledger lock %s was not taken: %s.", lock.path, type(error).__name__)
            raise self._unreadable("The run ledger lock was not taken.", error) from error
        try:
            latest = self.latest(RunKey().compute(run_input))
            if latest is None:
                return self._next(run_input, degraded, 1)
            if latest.status == RunStatus.RUNNING or (latest.status == RunStatus.COMPLETED and not force):
                self.logger.info("The run %s is not started again.", latest.run_id)
                return None
            return self._next(run_input, degraded, latest.attempt + 1)
        finally:
            lock.release()
