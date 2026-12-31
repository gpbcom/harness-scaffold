from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.file.digest.exception import SEFolderDigestLinkError, SEFolderDigestReadError


class FolderDigest:
    """The content hash of a folder.

    Attributes:
        ALGORITHM (ClassVar[str]): The name of the hash algorithm, which starts every hash.
        IGNORED (ClassVar[Tuple[str, ...]]): The names left out of a folder, at any depth.
        logger (Logger): The logger of the class.

    Notes:
        - The hash is the same on every system. For each file in sorted order, it is fed its POSIX path in UTF-8, a
          zero byte, its size in bytes as ASCII decimal, a zero byte, then its bytes as they are.
        - The content of a file is never logged.
    """

    ALGORITHM: ClassVar[str] = "sha256"
    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the digest.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, folder: Path) -> List[str]:
        """List the regular files below a folder.

        Args:
            folder (Path): The folder to list.

        Returns:
            List[str]: The POSIX paths relative to the folder, sorted, with no path that has an ignored part.

        Raises:
            SEFolderDigestLinkError: If the folder holds a symbolic link, which could reach a file outside it.
        """
        found: List[str] = []
        for path in folder.rglob("*"):
            relative = path.relative_to(folder)
            if any(part in self.IGNORED for part in relative.parts):
                continue
            if path.is_symlink():
                self.logger.error("The folder holds a symbolic link at %s.", relative.as_posix())
                raise SEFolderDigestLinkError(
                    f"The folder {folder} holds a symbolic link, {relative.as_posix()}.",
                    "Remove the link: the folder holds regular files only.",
                )
            if path.is_file():
                found.append(relative.as_posix())
        self.logger.debug("Listed %d files below %s.", len(found), folder)
        return sorted(found)

    def hash_of(self, folder: Path) -> str:
        """Hash the content of a folder.

        Args:
            folder (Path): The folder to hash.

        Returns:
            str: ``sha256:`` and the hex digest.

        Raises:
            SEFolderDigestLinkError: If the folder holds a symbolic link.
            SEFolderDigestReadError: If a file cannot be read.
        """
        digest = hashlib.sha256()
        for name in self.files(folder):
            try:
                content = (folder / name).read_bytes()
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", folder / name, type(error).__name__)
                raise SEFolderDigestReadError(
                    f"Cannot read the file {name} in {folder}.",
                    "Check that you may read every file of the folder.",
                ) from error
            digest.update(name.encode("utf-8") + b"\0" + str(len(content)).encode("ascii") + b"\0" + content)
        self.logger.debug("Hashed the folder %s.", folder)
        return f"{self.ALGORITHM}:{digest.hexdigest()}"
