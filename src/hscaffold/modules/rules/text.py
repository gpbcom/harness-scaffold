from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.modules.rules.exceptions import SERuleFileUnreadableError, SERuleFileUnwritableError


class RuleText:
    """The text files of the rules, read and written the same way on every system.

    Attributes:
        ENCODING (ClassVar[str]): The encoding of every file.
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of the temporary file written beside a target.
        BOM (ClassVar[str]): The byte order mark removed from the start of a text.
        logger (Logger): The logger of the class.

    Notes:
        - **The text of a file is never logged**, only paths.
        - The bytes written are UTF-8 with LF line ends, on every system.
    """

    ENCODING: ClassVar[str] = "utf-8"
    TEMPORARY_SUFFIX: ClassVar[str] = ".hscaffold-tmp"
    BOM: ClassVar[str] = "﻿"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> str:
        """Read a file as strict UTF-8 with LF line ends and no leading BOM.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SERuleFileUnreadableError: If the file cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            text = path.read_bytes().decode(self.ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SERuleFileUnreadableError(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        if text.startswith(self.BOM):
            text = text[len(self.BOM) :]
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def write(self, path: Path, text: str) -> bool:
        """Write a file atomically, with LF line ends, unless it already holds those bytes.

        Args:
            path (Path): The file to write, its missing parent folders being created.
            text (str): The text to write.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the bytes.

        Raises:
            SERuleFileUnwritableError: If the file cannot be written, and then the target is left as it was.
        """
        data = text.replace("\r\n", "\n").replace("\r", "\n").encode(self.ENCODING)
        temporary = Path(str(path) + self.TEMPORARY_SUFFIX)
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("%s already holds the text.", path)
                return False
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_bytes(data)
            os.replace(temporary, path)
        except OSError as error:
            temporary.unlink(missing_ok=True)
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SERuleFileUnwritableError(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)
        return True

    def remove(self, path: Path) -> None:
        """Remove a file, a missing one being ignored.

        Args:
            path (Path): The file to remove.

        Raises:
            SERuleFileUnwritableError: If the file cannot be removed.
        """
        try:
            path.unlink(missing_ok=True)
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
            raise SERuleFileUnwritableError(
                f"Cannot remove {path}.",
                "Check that you may write to its folder.",
            ) from error
        self.logger.info("Removed %s.", path)
