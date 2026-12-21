from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence
from uuid import uuid4


class Canary:
    """Plant a token in the code and search for it in every output.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file that holds the token.
        PREFIX (ClassVar[str]): The start of every token.
        token (Optional[str]): The planted token, ``None`` until planted.
        logger (Logger): The logger of the canary.
    """

    FILE_NAME: ClassVar[str] = ".hscaffold-canary"
    PREFIX: ClassVar[str] = "hscaffold-canary-"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the canary.

        Args:
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.token: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def plant(self, code: Path) -> str:
        """Write a new token in the canary file of the code folder.

        Args:
            code (Path): The code folder.

        Returns:
            str: The new token.

        Notes:
            - The token is never logged.
        """
        token = self.PREFIX + uuid4().hex
        (code / self.FILE_NAME).write_text(token, encoding="utf-8")
        self.token = token
        self.logger.info("Planted the canary in %s.", code / self.FILE_NAME)
        return token

    def scan(self, folders: Sequence[Path]) -> List[Path]:
        """Find the files below the folders that hold the token.

        Args:
            folders (Sequence[Path]): The folders to search.

        Returns:
            List[Path]: The files that hold the token, sorted.
        """
        if self.token is None:
            self.logger.debug("No canary is planted, nothing to scan.")
            return []
        needle = self.token.encode("utf-8")
        found: List[Path] = []
        for folder in folders:
            if not folder.is_dir():
                self.logger.debug("Skipped the missing folder %s.", folder)
                continue
            for path in folder.rglob("*"):
                if path.is_file() and needle in path.read_bytes():
                    self.logger.warning("The canary is in %s.", path)
                    found.append(path)
        self.logger.info("Scanned %d folders, %d files hold the canary.", len(folders), len(found))
        return sorted(found)

    def remove(self, code: Path) -> None:
        """Delete the canary file of the code folder.

        Args:
            code (Path): The code folder.
        """
        path = code / self.FILE_NAME
        if not path.exists():
            self.logger.debug("No canary file in %s.", code)
            return
        path.unlink()
        self.logger.info("Removed the canary file of %s.", code)
