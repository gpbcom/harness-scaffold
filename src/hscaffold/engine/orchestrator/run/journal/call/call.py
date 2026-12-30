from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.lock.exception import SELockError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.engine.orchestrator.run.journal.call.exception import (
    SECallJournalUnreadable,
    SECallJournalUnwritable,
)
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord


class CallJournal:
    """The journal of the one-off calls, one JSON line per call.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the journal of a project with a Git folder.
        GIT_FOLDER (ClassVar[str]): The Git folder of a project.
        ENGINE_FOLDER (ClassVar[str]): The folder of the engine inside the Git folder.
        HOME_FOLDER (ClassVar[str]): The folder of the engine inside the user's home.
        CALLS_FOLDER (ClassVar[str]): The folder of the journals inside the user's folder of the engine.
        SUFFIX (ClassVar[str]): The suffix of a journal under the user's home.
        LOCK_SUFFIX (ClassVar[str]): The suffix added to the journal to name its lock.
        LOCK_TIMEOUT_S (ClassVar[float]): Seconds an append waits at most for the lock.
        project (Path): The folder of the project.
        home (Path): The user's home folder.
        logger (Logger): The logger of the journal.
    """

    FILE_NAME: ClassVar[str] = "calls.jsonl"
    GIT_FOLDER: ClassVar[str] = ".git"
    ENGINE_FOLDER: ClassVar[str] = "hscaffold"
    HOME_FOLDER: ClassVar[str] = ".hscaffold"
    CALLS_FOLDER: ClassVar[str] = "calls"
    SUFFIX: ClassVar[str] = ".jsonl"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    LOCK_TIMEOUT_S: ClassVar[float] = 30.0

    def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the journal without touching the disk.

        Args:
            project (Path): The folder of the project.
            home (Optional[Path]): The user's home folder, ``Path.home()`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.project = project
        self.home = home if home else Path.home()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Give the file of the journal of the project.

        Returns:
            Path: The file in the Git folder of the project, else the one under the user's home.

        Notes:
            - A project whose ``.git`` is a file, such as a linked worktree, uses the file under the user's home.
        """
        git = self.project / self.GIT_FOLDER
        if git.is_dir():
            path = git / self.ENGINE_FOLDER / self.FILE_NAME
        else:
            digest = hashlib.sha256(str(self.project.resolve()).encode("utf-8")).hexdigest()
            path = self.home / self.HOME_FOLDER / self.CALLS_FOLDER / f"{digest}{self.SUFFIX}"
        self.logger.debug("The journal of the calls is %s.", path)
        return path

    def append(self, record: CallRecord) -> None:
        """Append the line of one call under the lock of the journal.

        Args:
            record (CallRecord): The record of the call.

        Raises:
            SECallJournalUnwritable: If the lock cannot be taken, or the folder or the file cannot be written.
        """
        path = self.path
        lock = FileLock(Path(f"{path}{self.LOCK_SUFFIX}"))
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            lock.acquire(self.LOCK_TIMEOUT_S)
            try:
                with path.open("a", encoding="utf-8", newline="\n") as handle:
                    handle.write(record.line() + "\n")
            finally:
                lock.release()
        except (OSError, SELockError) as error:
            self.logger.error("Cannot write the journal of the calls %s: %s.", path, type(error).__name__)
            raise SECallJournalUnwritable(
                f"The journal of the calls {path} cannot be written.",
                "Check that its folder is writable and that no other command holds its lock.",
            ) from error
        self.logger.info("Appended one line to the journal of the calls %s.", path)

    def read(self) -> List[CallRecord]:
        """Read the records of the journal, in the order they were appended.

        Returns:
            List[CallRecord]: One record per non-empty line, none when there is no file.

        Raises:
            SECallJournalUnreadable: If the file cannot be read, or a line is no record of a call.

        Notes:
            - It takes no lock, so a reader never waits for a writer.
        """
        path = self.path
        try:
            text = path.read_text(encoding="utf-8")
            records = [CallRecord.model_validate_json(line) for line in text.split("\n") if line]
        except FileNotFoundError:
            self.logger.debug("There is no journal of the calls %s yet.", path)
            return []
        except (OSError, UnicodeDecodeError, ValidationError, SEInvalidModelException) as error:
            self.logger.error("Cannot read the journal of the calls %s: %s.", path, type(error).__name__)
            raise SECallJournalUnreadable(
                f"The journal of the calls {path} cannot be read.",
                "Check that it is a readable file, and remove or fix the line that is not a call.",
            ) from error
        self.logger.debug("Read %d calls from %s.", len(records), path)
        return records
