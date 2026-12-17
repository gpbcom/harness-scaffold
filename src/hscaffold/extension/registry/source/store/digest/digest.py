from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceReadError


class ContentDigest:
    """The hash of the content of a pack folder, the same on every system.

    Attributes:
        IGNORED (ClassVar[Tuple[str, ...]]): The folder names left out, at any depth.
        ALGORITHM (ClassVar[str]): The name of the hash algorithm, which starts every hash.
        logger (Logger): The logger of the class.

    Notes:
        - For each file in sorted order, the hash is fed its POSIX path in UTF-8, a zero byte, its size in bytes as
          ASCII decimal, a zero byte, then its bytes as they are.
        - The content of a file is never logged.
    """

    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
    ALGORITHM: ClassVar[str] = "sha256"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the hasher.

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
            SEPackSourceReadError: If the folder holds a symbolic link, which could reach a file outside it.
        """
        found: List[str] = []
        for path in folder.rglob("*"):
            relative = path.relative_to(folder)
            if any(part in self.IGNORED for part in relative.parts):
                continue
            if path.is_symlink():
                self.logger.error("The pack holds a symbolic link at %s.", relative.as_posix())
                raise SEPackSourceReadError(
                    f"The pack holds a symbolic link, {relative.as_posix()}, in {folder}.",
                    "Remove the link from the pack: a pack holds regular files only.",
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
            SEPackSourceReadError: If a file cannot be read.
        """
        digest = hashlib.sha256()
        for name in self.files(folder):
            try:
                content = (folder / name).read_bytes()
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", folder / name, type(error).__name__)
                raise SEPackSourceReadError(
                    f"Cannot read the pack file {name} in {folder}.",
                    "Check that you may read every file of the pack.",
                ) from error
            digest.update(name.encode("utf-8") + b"\0" + str(len(content)).encode("ascii") + b"\0" + content)
        self.logger.debug("Hashed the folder %s.", folder)
        return f"{self.ALGORITHM}:{digest.hexdigest()}"
