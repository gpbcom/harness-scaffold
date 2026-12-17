from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecIdRecordUnreadable


class RetiredIdRecord:
    """The record of every ID that ``spec new`` gave in a folder, so that an ID is never reused.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the record, beside the folder README.
        HEADER (ClassVar[str]): The text written above the list.
        ENTRY_PATTERN (ClassVar[str]): The pattern of one listed ID.
        logger (Logger): Logger instance.
    """

    FILE_NAME: ClassVar[str] = "ids.md"
    HEADER: ClassVar[str] = "# Given IDs\n\nThis file is written by `hscaffold spec new` and must not be edited.\n\n"
    ENTRY_PATTERN: ClassVar[str] = r"^- (\S+)\s*$"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the record reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, folder: Path) -> Optional[str]:
        """Read the record file.

        Args:
            folder (Path): The specifications folder.

        Returns:
            Optional[str]: The text, or ``None`` when the file does not exist.

        Raises:
            SESpecIdRecordUnreadable: If the file cannot be read or is not UTF-8.
        """
        path = folder / self.FILE_NAME
        if not path.is_file():
            self.logger.debug("No record at %s.", path)
            return None
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The record %s cannot be read: %s.", path, type(error).__name__)
            raise SESpecIdRecordUnreadable(
                f"The record {path} cannot be read.",  # noqa: E501
                "Check that it is a UTF-8 text file you can read.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, folder: Path) -> List[str]:
        """List the IDs of the record.

        Args:
            folder (Path): The specifications folder.

        Returns:
            List[str]: The ID texts, in file order, empty when the file does not exist.

        Raises:
            SESpecIdRecordUnreadable: If the file cannot be read or is not UTF-8.
        """
        text = self._text(folder)
        if text is None:
            return []
        found: List[str] = []
        for line in text.splitlines():
            match = re.match(self.ENTRY_PATTERN, line)
            if match:
                found.append(match.group(1))
        self.logger.debug("Read %d IDs from the record of %s.", len(found), folder)
        return found

    def render(self, folder: Path, spec_id: SpecId) -> str:
        """Write the text of the record with one more ID, without writing the file.

        Args:
            folder (Path): The specifications folder.
            spec_id (SpecId): The ID to append.

        Returns:
            str: The record text, with ``HEADER`` first when the file does not exist yet.

        Raises:
            SESpecIdRecordUnreadable: If the file cannot be read or is not UTF-8.
        """
        text = self._text(folder)
        if text is None:
            text = self.HEADER
        elif not text.endswith("\n"):
            text += "\n"
        self.logger.debug("Rendered the record of %s with %s.", folder, spec_id.text)
        return f"{text}- {spec_id.text}\n"
