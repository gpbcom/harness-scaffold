from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.generation.scan.mcp.exception import (
    SEMcpAnswerFileUnreadable,
    SEMcpAnswerFileUnwritable,
)
from hscaffold.model.engine.managed.safety.mcp.answer.answer import McpAnswerRecord
from hscaffold.model.engine.managed.safety.mcp.answer.exception import SEInvalidMcpAnswerRecordException
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding


class McpAnswerFile:
    """The file of the answers the person gave about MCP servers, ``.hscaffold/mcp-answers.json``.

    Attributes:
        FOLDER_NAME (ClassVar[str]): The folder of the harness below the root.
        FILE_NAME (ClassVar[str]): The name of the answers file.
        KEY (ClassVar[str]): The only top-level key of the file.
        text_file (TextFile): The reader and writer of the file.
        logger (Logger): The logger of the file.
    """

    FOLDER_NAME: ClassVar[str] = ".hscaffold"
    FILE_NAME: ClassVar[str] = "mcp-answers.json"
    KEY: ClassVar[str] = "answers"

    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of the answers file.

        Args:
            text_file (Optional[TextFile]): The reader and writer of text files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, path: Path) -> SEMcpAnswerFileUnreadable:
        """Build the error of an answers file that cannot be read.

        Args:
            path (Path): The file.

        Returns:
            SEMcpAnswerFileUnreadable: The error to raise.
        """
        return SEMcpAnswerFileUnreadable(
            f"Cannot read the MCP answers of {path}.",
            "Fix the file, or remove it to be asked again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self, root: Path) -> Path:
        """Give the place of the answers file.

        Args:
            root (Path): The root of the scope.

        Returns:
            Path: ``.hscaffold/mcp-answers.json`` below the root.
        """
        return root / self.FOLDER_NAME / self.FILE_NAME

    def read(self, root: Path) -> List[McpAnswerRecord]:
        """Read the recorded answers.

        Args:
            root (Path): The root of the scope.

        Returns:
            List[McpAnswerRecord]: The answers, none when there is no file.

        Raises:
            SEMcpAnswerFileUnreadable: If the file cannot be read or is no answers file.
        """
        path = self.location(root)
        if not path.exists():
            self.logger.debug("No MCP answers at %s.", path)
            return []
        try:
            document = json.loads(self.text_file.read(path))
        except (SETextFileUnreadable, ValueError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise self._unreadable(path) from error
        if not isinstance(document, dict) or set(document) != {self.KEY} or not isinstance(document[self.KEY], list):
            self.logger.error("%s holds no list of answers.", path)
            raise self._unreadable(path)
        try:
            records = [McpAnswerRecord.model_validate(item) for item in document[self.KEY]]
        except (SEInvalidMcpAnswerRecordException, ValidationError) as error:
            self.logger.error("An answer of %s is refused: %s.", path, type(error).__name__)
            raise self._unreadable(path) from error
        self.logger.info("Read %d MCP answers.", len(records))
        return records

    def save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None:
        """Write the answers, sorted by path, server, kind and subject.

        Args:
            root (Path): The root of the scope.
            records (Sequence[McpAnswerRecord]): The answers to hold.

        Raises:
            SEMcpAnswerFileUnwritable: If the file cannot be written.
        """
        path = self.location(root)
        ordered = sorted(records, key=lambda item: (item.path, item.server, item.kind.value, item.subject))
        document = {self.KEY: [record.model_dump(mode="json") for record in ordered]}
        try:
            self.text_file.replace_text(path, json.dumps(document, indent=2, ensure_ascii=False) + "\n")
        except SETextFileUnwritable as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEMcpAnswerFileUnwritable(
                f"Cannot write the MCP answers of {path}.",
                "Check that you may write to the .hscaffold folder.",
            ) from error
        self.logger.info("Saved %d MCP answers.", len(ordered))

    def answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]:
        """Give the answer recorded for a finding of one version of a server entry.

        Args:
            records (Sequence[McpAnswerRecord]): The recorded answers.
            digest (str): The digest of the server entry.
            finding (McpFinding): The finding.

        Returns:
            Optional[McpAnswer]: The answer for the same digest, path, kind and subject, ``None`` otherwise.
        """
        wanted = (digest, finding.path, finding.kind, finding.subject)
        found = next(
            (item.answer for item in records if (item.digest, item.path, item.kind, item.subject) == wanted),
            None,
        )
        self.logger.debug("A finding of %s is %s.", finding.path, "answered" if found else "unanswered")
        return found
