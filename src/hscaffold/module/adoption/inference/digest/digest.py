"""The digest of a folder, which shows whether a run changed it (BR-F2-06)."""

from __future__ import annotations

# Standard library imports
import hashlib
import os
import stat
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.inference.digest.digest import FileDigest


class FolderDigest:
    """The digests of every file of one folder, taken before and after a run.

    Attributes:
        root (Path): The folder to digest.
        logger (Logger): The logger of the digest.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the digest of one folder.

        Args:
            root (Path): The folder to digest.
            logger (Optional[Logger]): The logger of the digest.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, error: OSError) -> None:
        """Stop the walk on a folder that cannot be listed.

        Args:
            error (OSError): The failure of the listing.

        Raises:
            OSError: Always, as a folder left out would hide its changes.
        """
        self.logger.error("Cannot list a folder to digest: %s.", error)
        raise error

    def _digest(self, path: Path) -> str:
        """Digest one entry without following a symlink.

        Args:
            path (Path): The entry.

        Returns:
            str: The sha256 of a symlink's target text, of a regular file's bytes, or of the type of any other entry.

        Notes:
            - Runs for every event: ``snapshot`` logs the number of digests.
            - **A pipe or a socket is never opened**, as reading it could block for ever.
        """
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            return hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
        if not stat.S_ISREG(mode):
            return hashlib.sha256(str(stat.S_IFMT(mode)).encode("utf-8")).hexdigest()
        with path.open(mode="rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    ############################
    # Publicly Exposed Methods #
    ############################

    def snapshot(self) -> List[FileDigest]:
        """Digest every file under the folder, ``.git`` included.

        Returns:
            List[FileDigest]: The sha256 hex digest of each file, sorted by its path relative to the folder.

        Raises:
            OSError: If a folder cannot be listed or a file cannot be read.
            SEFileDigestInvalidPath: If the name of a file holds a backslash.
        """
        digests: List[FileDigest] = []
        for folder, folders, files in os.walk(self.root, onerror=self._refuse):
            links = [name for name in folders if Path(folder, name).is_symlink()]
            for name in [*files, *links]:
                path = Path(folder, name)
                relative = path.relative_to(self.root).as_posix()
                digests.append(FileDigest(path=relative, sha256=self._digest(path)))
        self.logger.debug("Digested %d files of %s.", len(digests), self.root)
        return sorted(digests, key=lambda digest: digest.path)

    def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]:
        """List the files that differ between two snapshots.

        Args:
            before (Sequence[FileDigest]): The first snapshot.
            after (Sequence[FileDigest]): The second snapshot.

        Returns:
            List[str]: The sorted paths added, removed or with another digest.
        """
        paths = sorted({digest.path for digest in set(before) ^ set(after)})
        if paths:
            self.logger.warning("The folder %s changed: %s.", self.root, ", ".join(paths))
        else:
            self.logger.debug("The folder %s is unchanged.", self.root)
        return paths
