from __future__ import annotations

# Standard library imports
import os
import shutil
import stat
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional


class FileTree:
    """A folder with everything below it, removed whole, its read-only files included.

    Attributes:
        logger (Logger): The logger of the class.

    Notes:
        - Git marks its object files read-only, and Windows refuses to delete a read-only file: without this class, the
          copy of a repository stays on the disk there.
        - **A symbolic link is removed, and what it points to is never changed.**
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the remover.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _make_writable(self, folder: Path) -> None:
        """Give the owner every right on a folder and on what it holds, links left out.

        Args:
            folder (Path): The folder.
        """
        self.logger.debug("Making the content of %s writable.", folder)
        os.chmod(folder, stat.S_IRWXU)
        for parent, folders, files in os.walk(folder):
            for name in folders + files:
                path = os.path.join(parent, name)
                if not os.path.islink(path):
                    os.chmod(path, stat.S_IRWXU)

    ############################
    # Publicly Exposed Methods #
    ############################

    def remove(self, folder: Path) -> None:
        """Remove a folder and everything below it.

        Args:
            folder (Path): The folder, which exists.

        Raises:
            OSError: If something cannot be removed, even once it is writable.
        """
        try:
            shutil.rmtree(folder)
        except PermissionError as error:
            self.logger.debug("Cannot remove %s yet: %s.", folder, type(error).__name__)
            self._make_writable(folder)
            shutil.rmtree(folder)
        self.logger.debug("Removed the folder %s.", folder)

    def discard(self, folder: Path) -> bool:
        """Remove a folder if it is there, and carry on when it cannot be removed.

        Args:
            folder (Path): The folder.

        Returns:
            bool: ``True`` when the folder is gone.
        """
        if not folder.exists():
            return True
        try:
            self.remove(folder)
        except OSError as error:
            self.logger.warning("Left the folder %s behind: %s.", folder, type(error).__name__)
            return False
        return True
