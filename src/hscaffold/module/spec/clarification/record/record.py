from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion


class ClarificationRecord:
    """The record of the clarification questions of one run, and the closed questions of every run.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the records, relative to the project root.
        RUN_FORMAT (ClassVar[str]): The format of the default name of a run, a UTC time.
        SUFFIX (ClassVar[str]): The suffix of a record file.
        root (Path): The project root.
        run (str): The name of this run.
        logger (Logger): Logger instance.

    Notes:
        - **No content of a record is logged**, only the file name and the type of an error.
        - A record that cannot be used never stops a check: it is passed over with a warning.
        - Creating the record writes nothing.
    """

    FOLDER: ClassVar[str] = ".hscaffold/clarifications"
    RUN_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%S%fZ"
    SUFFIX: ClassVar[str] = ".json"

    def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the record of a run.

        Args:
            root (Path): The project root.
            run (Optional[str]): The name of the run, the current UTC time by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.run = run if run is not None else datetime.now(UTC).strftime(self.RUN_FORMAT)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keys(self, path: Path) -> Optional[Set[Tuple[str, str, str, str]]]:
        """Read the keys of the closed questions of one record file.

        Args:
            path (Path): The record file.

        Returns:
            Optional[Set[Tuple[str, str, str, str]]]: The keys, or ``None`` when the file has the wrong shape.

        Raises:
            SETextFileUnreadable: If the file cannot be read.
            json.JSONDecodeError: If the file is not JSON.
            ValidationError: If a question is invalid.
            SEInvalidModelException: If a question is invalid for its own rules.
        """
        self.logger.debug("Reading the record %s.", path.name)
        data = json.loads(TextFile().read(path))
        items = data.get("questions") if isinstance(data, dict) else None
        if not isinstance(items, list):
            return None
        questions: List[ClarificationQuestion] = [ClarificationQuestion.model_validate(item) for item in items]
        return {question.key for question in questions if question.is_closed}

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the file of this run.

        Returns:
            Path: The record file, in the clarifications folder.
        """
        return self.root / self.FOLDER / (self.run + self.SUFFIX)

    def closed(self) -> Set[Tuple[str, str, str, str]]:
        """Collect the keys of the questions that stay closed, from every record of the folder.

        Returns:
            Set[Tuple[str, str, str, str]]: The key of every closed question, empty when the folder does not exist.
        """
        folder = self.root / self.FOLDER
        keys: Set[Tuple[str, str, str, str]] = set()
        if not folder.is_dir():
            self.logger.debug("No clarifications folder at %s.", folder)
            return keys
        for path in sorted(folder.glob("*" + self.SUFFIX)):
            try:
                found = self._keys(path)
            except (SETextFileUnreadable, json.JSONDecodeError, ValidationError, SEInvalidModelException) as error:
                self.logger.warning("Passed over the record %s: %s.", path.name, type(error).__name__)
                continue
            if found is None:
                self.logger.warning("Passed over the record %s: wrong shape.", path.name)
                continue
            keys |= found
        self.logger.info("Found %d closed questions in %s.", len(keys), folder)
        return keys

    def write(self, questions: Sequence[ClarificationQuestion]) -> None:
        """Write the questions of this run, replacing the file of the run.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions of the run.

        Raises:
            SETextFileUnwritable: If the file cannot be written.
        """
        payload = {
            "questions": [question.model_dump(mode="json", by_alias=True) for question in questions],
            "run": self.run,
        }
        text = json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        TextFile().replace_text(self.path, text)
        self.logger.info("Recorded %d questions in %s.", len(questions), self.path.name)
