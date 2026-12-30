from __future__ import annotations

# Standard library imports
from hashlib import sha256
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set


class CodeFingerprint:
    """Fingerprint the code files a verdict judged, so that a later change can be seen (BR-F5-07).

    Attributes:
        ABSENT (ClassVar[str]): What stands for the content of a file that does not exist.
        root (Path): The checkout the paths are relative to.
        logger (Logger): The logger of the fingerprint.

    Notes:
        - The digest is the same on every platform: the relative POSIX paths are sorted and the bytes read as they are.
        - **No content of a file is ever logged**, only paths and counts.
    """

    ABSENT: ClassVar[str] = "absent"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the fingerprint.

        Args:
            root (Path): The checkout the paths are relative to.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, paths: Sequence[str]) -> List[str]:
        """Give the files that the paths cover.

        Args:
            paths (Sequence[str]): Relative POSIX paths, one ending in ``/`` being a folder.

        Returns:
            List[str]: The relative POSIX paths, sorted, each once, a folder replaced by every file below it.
        """
        files: Set[str] = set()
        for path in paths:
            if path.endswith("/"):
                files.update(
                    found.relative_to(self.root).as_posix()
                    for found in (self.root / path).rglob("*")
                    if found.is_file()
                )
            else:
                files.add(path)
        self.logger.debug("The %d paths cover %d files of %s.", len(paths), len(files), self.root)
        return sorted(files)

    def digest(self, paths: Sequence[str]) -> str:
        """Hash the path and the exact bytes of each file that the paths cover.

        Args:
            paths (Sequence[str]): Relative POSIX paths, one ending in ``/`` being a folder.

        Returns:
            str: The hexadecimal SHA-256.

        Notes:
            - Each path is ended by a null byte and each content preceded by its size, so that no two sets of files
              give the same input. A missing file has ``ABSENT`` in place of a size.
        """
        hasher = sha256()
        files = self.files(paths)
        for name in files:
            hasher.update(name.encode("utf-8", "surrogateescape") + b"\0")
            path = self.root / name
            if not path.is_file():
                hasher.update(self.ABSENT.encode("utf-8") + b"\0")
                continue
            content = path.read_bytes()
            hasher.update(str(len(content)).encode("utf-8") + b"\0")
            hasher.update(content)
        self.logger.debug("Took the fingerprint of %d files of %s.", len(files), self.root)
        return hasher.hexdigest()
