from __future__ import annotations

# Standard library imports
import hashlib
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.module.qa.persona.exception import SEPersonaSpecsMissing
from hscaffold.module.spec.tree.tree import SpecTree


class SpecBundle:
    """The specification files of a project, indexed, hashed and exported for the read-only agent.

    Attributes:
        HIDDEN (ClassVar[str]): The start of the name of a hidden folder, left out of the bundle.
        folder (Path): The specifications folder.
        logger (Logger): The logger of the bundle.
    """

    HIDDEN: ClassVar[str] = "."

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create a bundle.

        Args:
            folder (Path): The specifications folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: Path) -> str:
        """Give the path of a file below the folder.

        Args:
            path (Path): The file.

        Returns:
            str: The path with ``/``, relative to the folder.
        """
        return path.relative_to(self.folder).as_posix()

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self) -> List[Path]:
        """List the files of the bundle.

        Returns:
            List[Path]: Every regular file below the folder sorted by relative POSIX path, but those below a hidden
                folder.

        Raises:
            SEPersonaSpecsMissing: If the folder is not a directory.
        """
        if not self.folder.is_dir():
            self.logger.error("The specifications folder %s is not a directory.", self.folder)
            raise SEPersonaSpecsMissing(
                f"The specifications folder {self.folder} is not a directory.",
                "Create the folder or give the right one.",
            )
        found: List[Path] = []
        for current, folders, names in os.walk(self.folder):
            folders[:] = [name for name in folders if not name.startswith(self.HIDDEN)]
            found.extend(Path(current) / name for name in names if (Path(current) / name).is_file())
        found.sort(key=self._relative)
        self.logger.debug("Found %d files below %s.", len(found), self.folder)
        return found

    def ids(self) -> List[str]:
        """List the specification IDs of the folder.

        Returns:
            List[str]: The sorted, distinct IDs.

        Raises:
            SEPersonaSpecsMissing: If the folder is not a directory.
        """
        if not self.folder.is_dir():
            self.logger.error("The specifications folder %s is not a directory.", self.folder)
            raise SEPersonaSpecsMissing(
                f"The specifications folder {self.folder} is not a directory.",
                "Create the folder or give the right one.",
            )
        tree = SpecTree(self.folder)
        for path in tree.paths():
            tree.add(path)
        found = sorted(tree.by_id)
        self.logger.debug("Found %d specification IDs.", len(found))
        return found

    def checksum(self) -> str:
        """Compute the checksum of the bundle.

        Returns:
            str: The lower-case hexadecimal SHA-256 of every relative path and every content, with the Windows line ends
                turned into Unix ones.

        Raises:
            SEPersonaSpecsMissing: If the folder is not a directory.
        """
        digest = hashlib.sha256()
        for path in self.files():
            digest.update(self._relative(path).encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
            digest.update(b"\0")
        value = digest.hexdigest()
        self.logger.debug("Computed the checksum %s.", value)
        return value

    def export(self, target: Path) -> Path:
        """Copy the files of the bundle below a folder.

        Args:
            target (Path): The folder the read-only agent works in.

        Returns:
            Path: The target.

        Raises:
            SEPersonaSpecsMissing: If the folder is not a directory.
        """
        files = self.files()
        for path in files:
            destination = target / self._relative(path)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        self.logger.info("Exported %d files to %s.", len(files), target)
        return target
