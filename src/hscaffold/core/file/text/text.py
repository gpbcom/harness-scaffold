from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable


class TextFile:
    """The text of a template or a managed file: read and written by this class only.

    Attributes:
        BYTE_ORDER_MARK (ClassVar[str]): The byte order mark removed from the start of a text.
        ENCODING (ClassVar[str]): The encoding of every file.
        LINE_END (ClassVar[str]): The only line end of a text.
        logger (Logger): The logger of the file.

    Notes:
        - **No text and no exception message is ever logged**, only paths and type names.
        - Bytes are read and written, so that no system translates a line end.
    """

    BYTE_ORDER_MARK: ClassVar[str] = "﻿"
    ENCODING: ClassVar[str] = "utf-8"
    LINE_END: ClassVar[str] = "\n"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of text files.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, text: str) -> str:
        """Remove one leading byte order mark and turn every line end into a line feed.

        Args:
            text (str): The text to normalise.

        Returns:
            str: The text, with nothing else changed.
        """
        self.logger.debug("Normalising a text of %d characters.", len(text))
        if text.startswith(self.BYTE_ORDER_MARK):
            text = text[len(self.BYTE_ORDER_MARK) :]
        return text.replace("\r\n", self.LINE_END).replace("\r", self.LINE_END)

    def read(self, path: Path) -> str:
        """Read a file as strict UTF-8 and normalise its text.

        Args:
            path (Path): The file to read.

        Returns:
            str: The normalised text.

        Raises:
            SETextFileUnreadable: If the path does not exist, is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            text = path.read_bytes().decode(self.ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SETextFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        self.logger.info("Read %s.", path)
        return self.normalise(text)

    def write(self, path: Path, text: str) -> None:
        """Write a normalised text as UTF-8 bytes, creating the missing parent folders.

        Args:
            path (Path): The file to write.
            text (str): The text to write.

        Raises:
            SETextFileUnwritable: If the file cannot be written.
        """
        self.logger.debug("Writing %s.", path)
        data = self.normalise(text).encode(self.ENCODING)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SETextFileUnwritable(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)
