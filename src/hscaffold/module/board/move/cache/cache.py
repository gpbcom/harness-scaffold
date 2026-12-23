from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.move.exception import SEBoardMoveCacheUnwritable


class BoardCacheFile:
    """Read and write the untracked board cache, ``<git-dir>/hscaffold/board-items.json`` (E-F6-01).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the file, in the Git folder.
        NAME (ClassVar[str]): The name of the file.
        GIT_DIR_PREFIX (ClassVar[str]): The prefix of the line of a ``.git`` file that names the Git folder.
        root (Path): The root of the project.
        logger (Logger): Logger instance.

    Notes:
        - The bytes written are the same on every system: UTF-8 with LF line ends.
        - **The file is never tracked**, since it lives in the Git folder (BR-F6-02).
        - A missing or damaged file reads as an empty cache, which is then rebuilt (UC-F6-02, 5a).
        - **No content is ever logged or quoted in an error**, only the path and the type of the error.
    """

    FOLDER: ClassVar[str] = "hscaffold"
    NAME: ClassVar[str] = "board-items.json"
    GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handle.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_dir(self) -> Path:
        """Find the Git folder of the project.

        Returns:
            Path: ``root/.git`` when it is a folder, else the folder of its ``gitdir:`` line, resolved against the root.
        """
        dot_git = self.root / ".git"
        if dot_git.is_file():
            try:
                text = dot_git.read_text(encoding="utf-8")
            except (OSError, ValueError) as error:
                self.logger.warning("Git file %s cannot be read: %s.", dot_git, type(error).__name__)
                return dot_git
            for line in text.splitlines():
                if line.startswith(self.GIT_DIR_PREFIX):
                    target = Path(line[len(self.GIT_DIR_PREFIX) :].strip())
                    self.logger.debug("Git folder of %s is %s.", self.root, target)
                    return target if target.is_absolute() else self.root / target
        return dot_git

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Return the path of the board cache.

        Returns:
            Path: ``<git-dir>/hscaffold/board-items.json``.
        """
        return self._git_dir() / self.FOLDER / self.NAME

    def read(self) -> BoardCache:
        """Read the board cache.

        Returns:
            BoardCache: The cache, empty when the file is missing, unreadable or damaged.
        """
        path = self.path()
        try:
            cache = BoardCache.model_validate(json.loads(path.read_text(encoding="utf-8")))
        except FileNotFoundError:
            self.logger.debug("No board cache at %s.", path)
            return BoardCache()
        except (OSError, ValueError, RecursionError, SEInvalidModelException) as error:
            self.logger.warning("Board cache %s is rebuilt: %s.", path, type(error).__name__)
            return BoardCache()
        self.logger.info("Read %d entries from %s.", len(cache.entries), path)
        return cache

    def write(self, cache: BoardCache) -> None:
        """Write the board cache, creating its folders.

        Args:
            cache (BoardCache): The cache to write.

        Raises:
            SEBoardMoveCacheUnwritable: If the file cannot be written.
        """
        path = self.path()
        text = json.dumps(cache.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True) + "\n"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        except OSError as error:
            self.logger.error("Board cache %s cannot be written: %s.", path, type(error).__name__)
            raise SEBoardMoveCacheUnwritable(
                f"{path} cannot be written: {type(error).__name__}.",
                "Check that the Git folder is writable.",
            ) from error
        self.logger.info("Wrote %d entries to %s.", len(cache.entries), path)
