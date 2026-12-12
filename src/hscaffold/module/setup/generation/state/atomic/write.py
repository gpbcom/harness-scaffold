from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.module.setup.generation.state.atomic.exception import SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable


class AtomicWrite:
    """Write files through a temporary name and a rename, and remove the leftovers of an interrupted step.

    Attributes:
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of the temporary file written beside its target.
        logger (Logger): The logger of the writer.

    Notes:
        - A kill never leaves a half-written target, as ``os.replace`` is atomic (BR-F1-05, NFR-REL-04).
        - It logs paths and counts, never content.
    """

    TEMPORARY_SUFFIX: ClassVar[str] = ".hscaffold-tmp"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def temporary_path(self, target: Path) -> Path:
        """Return the temporary path of a target, in its own folder.

        Args:
            target (Path): The file to write.

        Returns:
            Path: The target's name followed by ``TEMPORARY_SUFFIX``.
        """
        return target.with_name(target.name + self.TEMPORARY_SUFFIX)

    def write(self, target: Path, content: bytes) -> bool:
        """Write bytes to a file through a temporary file and a rename.

        Args:
            target (Path): The file to write.
            content (bytes): The exact bytes to hold.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the bytes.

        Raises:
            SEAtomicWriteUnwritable: If the file or its folders cannot be written.
        """
        self.logger.debug("Writing %s.", target)
        if target.is_file() and target.read_bytes() == content:
            self.logger.debug("The file %s already holds the bytes.", target)
            return False
        temporary = self.temporary_path(target)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_bytes(content)
            os.replace(temporary, target)
        except OSError as error:
            if temporary.is_file():
                self.logger.warning("Removing the temporary file %s.", temporary)
                temporary.unlink(missing_ok=True)
            self.logger.error("Cannot write %s (%s).", target, type(error).__name__)
            raise SEAtomicWriteUnwritable(
                f"Cannot write the file {target}.",
                "Check that the folder is writable, then run the setup again.",
            ) from error
        self.logger.info("Wrote %s (%d bytes).", target, len(content))
        return True

    def remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:
        """Remove the temporary files an interrupted step left.

        Args:
            root (Path): The folder the relative paths start from.
            files (Sequence[str]): The relative POSIX paths the step writes.

        Returns:
            List[Path]: The removed paths, in the order of ``files``.

        Raises:
            SEAtomicWriteLeftoverStuck: If a leftover cannot be removed.
        """
        removed: List[Path] = []
        for relative in files:
            leftover = self.temporary_path(root / relative)
            if not leftover.is_file():
                continue
            try:
                leftover.unlink()
            except OSError as error:
                self.logger.error("Cannot remove %s (%s).", leftover, type(error).__name__)
                raise SEAtomicWriteLeftoverStuck(
                    f"Cannot remove the leftover file {leftover}.",
                    "Remove it by hand, then run the setup again.",
                ) from error
            self.logger.debug("Removed the leftover %s.", leftover)
            removed.append(leftover)
        self.logger.info("Removed %d leftover files.", len(removed))
        return removed
