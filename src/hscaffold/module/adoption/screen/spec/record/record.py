from __future__ import annotations

# Standard library imports
import hashlib
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.adoption.screen.draft.record.record import DraftRecord
from hscaffold.module.adoption.screen.spec.exception import SEDrawingRecordUnreadableError


class DraftRecordFile:
    """The record of the drawing, ``screen-drawing.json``, read and written by this class only.

    Attributes:
        NAME (ClassVar[str]): The name of the record file.
        INDENT_SPACES (ClassVar[int]): The spaces of one level of the JSON.
        file (Path): The record file.
        files (TextFile): The reader and writer of the text.
        logger (Logger): The logger of the file.

    Notes:
        - **The same record gives the same bytes**, and a file that holds them is not touched (NFR-REL-01).
    """

    NAME: ClassVar[str] = "screen-drawing.json"
    INDENT_SPACES: ClassVar[int] = 2

    def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None:
        """Create the record file, without reading it.

        Args:
            root (Path): The root of the project.
            folder (str): The retro-specs folder, relative to the root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.files = TextFile()
        self.file = root / folder / self.NAME

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Give the record file.

        Returns:
            Path: The file, ``NAME`` below the retro-specs folder.
        """
        return self.file

    def read(self) -> DraftRecord:
        """Read the record.

        Returns:
            DraftRecord: The record, an empty one when the file does not exist.

        Raises:
            SEDrawingRecordUnreadableError: If the file cannot be read or validated.
        """
        if not self.path.exists():
            self.logger.debug("%s does not exist.", self.path)
            return DraftRecord()
        try:
            record = DraftRecord.model_validate(json.loads(self.files.read(self.path)))
        except (SETextFileUnreadable, SEInvalidModelException, ValueError) as error:
            self.logger.error("Cannot read %s: %s.", self.path, type(error).__name__)
            raise SEDrawingRecordUnreadableError(
                f"Cannot read the record of the drawing {self.path.as_posix()}.",
                "Repair it or remove it, then run the command again.",
            ) from error
        self.logger.info("Read %d entries from %s.", len(record.entries), self.path)
        return record

    def write(self, record: DraftRecord) -> bool:
        """Write the record with its entries in their stable order, creating the folder when needed.

        Args:
            record (DraftRecord): The record.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the text.

        Raises:
            SEDrawingRecordUnreadableError: If the file cannot be written.
        """
        entries = sorted(record.entries, key=lambda entry: (entry.interface, entry.route))
        data = record.model_copy(update={"entries": entries}).model_dump(mode="json", by_alias=True)
        text = json.dumps(data, indent=self.INDENT_SPACES, sort_keys=True, ensure_ascii=False) + "\n"
        try:
            written = self.files.replace_text(self.path, text)
        except (SETextFileUnwritable, OSError) as error:
            self.logger.error("Cannot write %s: %s.", self.path, type(error).__name__)
            raise SEDrawingRecordUnreadableError(
                f"Cannot write the record of the drawing {self.path.as_posix()}.",
                "Check that its folder can be created and written, then run the command again.",
            ) from error
        self.logger.info("Saved the record to %s (written: %s).", self.path, written)
        return written

    def digest(self, paths: Sequence[Path], template: str) -> str:
        """Compute the digest of what a screen specification is drawn from.

        Args:
            paths (Sequence[Path]): The code files and screenshots, in the order to hash them.
            template (str): The text of the screen page template.

        Returns:
            str: ``sha256:`` and the SHA-256 of the bytes of each path, then of the UTF-8 template.

        Raises:
            SEDrawingRecordUnreadableError: If a path that exists cannot be read.

        Notes:
            - A missing path counts as no bytes.
        """
        hasher = hashlib.sha256()
        for path in paths:
            try:
                hasher.update(path.read_bytes())
            except FileNotFoundError:
                self.logger.warning("%s is missing, so it adds nothing to the digest.", path)
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
                raise SEDrawingRecordUnreadableError(
                    f"Cannot read {path.as_posix()} to record what was drawn.",
                    "Check that it is a file you may read, then run the command again.",
                ) from error
        hasher.update(template.encode("utf-8"))
        self.logger.debug("Hashed %d paths and the template.", len(paths))
        return f"{TextFile.DIGEST_PREFIX}{hasher.hexdigest()}"
