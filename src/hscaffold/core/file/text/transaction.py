from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional

# First-party imports
from hscaffold.module.spec.exception import SESpecPageUnwritable


class SpecWriteTransaction:
    """Writes a set of files, all or none.

    Attributes:
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of the temporary sibling a file is written to first.
        logger (Logger): The logger of the transaction.

    Notes:
        - **It never creates a folder**: a missing parent folder is a failure.
        - No content of a file is logged, only paths and counts.
    """

    TEMPORARY_SUFFIX: ClassVar[str] = ".hscaffold-tmp"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the transaction.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rollback(self, done: Dict[Path, Optional[bytes]], temporary: List[Path]) -> None:
        """Put the replaced files back, remove the new ones and every temporary file.

        Args:
            done (Dict[Path, Optional[bytes]]): The files already replaced, with their previous bytes or ``None``.
            temporary (List[Path]): The temporary files that may still exist.
        """
        for path, previous in done.items():
            try:
                if previous is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(previous)
            except OSError as error:
                self.logger.warning("Could not put back %s: %s.", path, type(error).__name__)
        for path in temporary:
            try:
                path.unlink(missing_ok=True)
            except OSError as error:
                self.logger.warning("Could not remove %s: %s.", path, type(error).__name__)
        self.logger.debug("Rolled back %d files.", len(done))

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, texts: Mapping[Path, str]) -> None:
        """Write every text as UTF-8, each to a temporary sibling first, then moved with ``os.replace``.

        Args:
            texts (Mapping[Path, str]): The text of each file, written in the order given.

        Raises:
            SESpecPageUnwritable: When one write fails, after every file is back as it was.
        """
        done: Dict[Path, Optional[bytes]] = {}
        temporary: List[Path] = []
        for path, text in texts.items():
            sibling = path.with_name(path.name + self.TEMPORARY_SUFFIX)
            try:
                previous = path.read_bytes() if path.is_file() else None
                temporary.append(sibling)
                sibling.write_bytes(text.encode("utf-8"))
                os.replace(sibling, path)
            except OSError as error:
                self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
                self._rollback(done, temporary)
                raise SESpecPageUnwritable(
                    f"Cannot write {path}: {type(error).__name__}.",
                    "Check that the folder exists and can be written, then run the command again.",
                ) from error
            done[path] = previous
            self.logger.debug("Wrote %s.", path)
        self.logger.info("Wrote %d files.", len(done))
