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
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable, SEJournalUnwritable
from hscaffold.model.engine.orchestrator.run.journal.exception import SEInvalidRunJournalException
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.journal.task.exception import SEInvalidJournalTaskException


class JournalStateFile:
    """The file state.json of a ticket's run journal: read, validated and written by this class only.

    Attributes:
        FOLDER_NAME (str): The folder of the journals, in the Git directory.
        FILE_NAME (str): The name of the journal file.
        TEMPORARY_PREFIX (str): The start of the name of a temporary file.
        TEMPORARY_SUFFIX (str): The end of the name of a temporary file.
        logger (Logger): The logger of the file.

    Notes:
        - **No content of the journal is ever logged**, only paths and type names.
        - The write goes through a temporary file and a rename, so a reader never sees a half-written journal.
    """

    FOLDER_NAME: ClassVar[str] = "hscaffold"
    FILE_NAME: ClassVar[str] = "state.json"
    TEMPORARY_PREFIX: ClassVar[str] = ".state.json."
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the file's reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_text(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEJournalUnreadable: If the path cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"Cannot read the journal {path}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error

    def _parse_json(self, path: Path, text: str) -> JsonValue:
        """Parse JSON text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The JSON text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEJournalUnreadable: If the text is not valid JSON.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = json.loads(text)
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"Cannot parse the journal {path} at line {error.lineno}, column {error.colno}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error
        return data

    def _to_model(self, path: Path, data: JsonValue) -> RunJournal:
        """Validate parsed data as a run journal.

        Args:
            path (Path): The file the data comes from, named in the refusal.
            data (JsonValue): The parsed content of state.json.

        Returns:
            RunJournal: The validated journal.

        Raises:
            SEJournalUnreadable: If the journal or one of its tasks is invalid.
        """
        self.logger.debug("Validating %s.", path)
        try:
            return RunJournal.model_validate(data)
        except (SEInvalidRunJournalException, SEInvalidJournalTaskException) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"The journal {path} is invalid: {error.cause}",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or self.FILE_NAME
            self.logger.error("Refused %s at %s.", path, location)
            raise SEJournalUnreadable(
                f"The journal {path} is invalid at {location}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error

    def _remove_leftovers(self, git_dir: Path, ticket: str) -> None:
        """Remove the temporary files that a killed write left in the journal's folder.

        Args:
            git_dir (Path): The Git directory.
            ticket (str): The ticket ID.

        Raises:
            SEJournalUnwritable: If a leftover cannot be removed.
        """
        for leftover in self.leftovers(git_dir, ticket):
            try:
                leftover.unlink(missing_ok=True)
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", leftover, type(error).__name__)
                raise SEJournalUnwritable(
                    f"Cannot remove the leftover {leftover}.",
                    "Check that you may write to the folder, then run the ticket again.",
                ) from error
            self.logger.debug("Removed the leftover %s.", leftover)

    def _write_atomically(self, target: Path, payload: bytes) -> None:
        """Write bytes to a temporary file of the target's folder, then rename it over the target.

        Args:
            target (Path): The file to replace.
            payload (bytes): The bytes to write.

        Raises:
            SEJournalUnwritable: If the folder or the file cannot be written.
        """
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
            raise SEJournalUnwritable(
                f"Cannot write the journal {target}.",
                "Check that the folder can be created and that you may write to it.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self, git_dir: Path, ticket: str) -> Path:
        """Give the place of the journal of a ticket.

        Args:
            git_dir (Path): The Git directory.
            ticket (str): The ticket ID.

        Returns:
            Path: The path of state.json in the ticket's folder.
        """
        return git_dir / self.FOLDER_NAME / ticket / self.FILE_NAME

    def exists(self, git_dir: Path, ticket: str) -> bool:
        """Tell whether the ticket has a journal.

        Args:
            git_dir (Path): The Git directory.
            ticket (str): The ticket ID.

        Returns:
            bool: ``True`` when state.json exists.
        """
        return self.location(git_dir, ticket).exists()

    def read(self, git_dir: Path, ticket: str) -> Optional[RunJournal]:
        """Read the journal of a ticket, if there is one.

        Args:
            git_dir (Path): The Git directory.
            ticket (str): The ticket ID.

        Returns:
            Optional[RunJournal]: The journal, or ``None`` when its file does not exist.

        Raises:
            SEJournalUnreadable: If the file is unreadable or holds another ticket.
        """
        path = self.location(git_dir, ticket)
        if not path.exists():
            self.logger.debug("No journal at %s.", path)
            return None
        journal = self.parse(path)
        if journal.ticket != ticket:
            self.logger.error("The journal %s holds another ticket.", path)
            raise SEJournalUnreadable(
                f"The journal {path} holds another ticket than {ticket}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            )
        return journal

    def parse(self, path: Path) -> RunJournal:
        """Read, parse and validate a state.json file.

        Args:
            path (Path): The file to parse.

        Returns:
            RunJournal: The validated journal.
        """
        self.logger.debug("Parsing the journal %s.", path)
        data = self._parse_json(path, self._read_text(path))
        journal = self._to_model(path, data)
        self.logger.info("Parsed %s.", path)
        return journal

    def to_json(self, journal: RunJournal) -> str:
        """Render a journal as JSON text.

        Args:
            journal (RunJournal): The journal to render.

        Returns:
            str: The JSON text, keys sorted and tasks in journal order, ending with one line end.
        """
        self.logger.debug("Rendering the journal as JSON.")
        data = journal.model_dump(mode="json", by_alias=True, exclude_none=True)
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def leftovers(self, git_dir: Path, ticket: str) -> List[Path]:
        """List the temporary files in the journal's folder.

        Args:
            git_dir (Path): The Git directory.
            ticket (str): The ticket ID.

        Returns:
            List[Path]: The temporary files, sorted.
        """
        folder = self.location(git_dir, ticket).parent
        if not folder.is_dir():
            self.logger.debug("No journal folder at %s.", folder)
            return []
        return sorted(folder.glob(f"{self.TEMPORARY_PREFIX}*{self.TEMPORARY_SUFFIX}"))

    def save(self, journal: RunJournal, git_dir: Path) -> Path:
        """Write the journal of its ticket through a temporary file and a rename.

        Args:
            journal (RunJournal): The journal to write.
            git_dir (Path): The Git directory.

        Returns:
            Path: The path written.

        Raises:
            SEJournalUnwritable: If the folder or the file cannot be written.
        """
        target = self.location(git_dir, journal.ticket)
        payload = self.to_json(journal).encode("utf-8")
        self._remove_leftovers(git_dir, journal.ticket)
        try:
            unchanged = target.is_file() and target.read_bytes() == payload
        except OSError:
            unchanged = False
        if unchanged:
            self.logger.debug("The journal %s is unchanged.", target)
            return target
        self._write_atomically(target, payload)
        self.logger.info("Saved %s.", target)
        return target
