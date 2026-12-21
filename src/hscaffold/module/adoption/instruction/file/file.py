from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Union

# First-party imports
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap


class InstructionFile:
    """Reader of one instruction file of the project, safe and read-only.

    Attributes:
        SIZE_BYTES_MAX (ClassVar[int]): The largest file read, in bytes.
        BINARY_PROBE_BYTES (ClassVar[int]): The number of leading bytes searched for a NUL byte.
        root (Path): The resolved root of the project.
        logger (Logger): The logger of the reader.

    Notes:
        - **The content of a file is never logged.**
    """

    SIZE_BYTES_MAX: ClassVar[int] = 1048576
    BINARY_PROBE_BYTES: ClassVar[int] = 8192

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.root = root.resolve()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap(
        self,
        path: Path,
        read_by: str,
        reason: InstructionGapReason,
        size_bytes: Optional[int] = None,
    ) -> InstructionGap:
        """Build the gap of a file not read, and log it.

        Args:
            path (Path): The file.
            read_by (str): The id of the adapter that found it.
            reason (InstructionGapReason): Why it was not read.
            size_bytes (Optional[int]): Its size, in bytes, when known.

        Returns:
            InstructionGap: The gap.
        """
        relative = self.relative(path)
        self.logger.warning("The instruction file %s is not read: %s.", relative, reason.value)
        return InstructionGap(
            path=relative if relative is not None else path.name,
            reason=reason,
            read_by=read_by,
            size_bytes=size_bytes,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def relative(self, path: Path) -> Optional[str]:
        """Give the path of a file relative to the root.

        Args:
            path (Path): The file.

        Returns:
            Optional[str]: The POSIX path under the root, or ``None`` when the file is outside the root.
        """
        try:
            return path.resolve().relative_to(self.root).as_posix()
        except ValueError:
            self.logger.debug("A path is outside the project root.")
            return None

    def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]:
        """Read one instruction file.

        Args:
            path (Path): The file, under the root.
            read_by (str): The id of the adapter that found it.

        Returns:
            Union[str, InstructionGap]: The text, with a byte-order mark dropped and line endings turned into
                a line feed, or the gap saying why the file was not read.
        """
        try:
            size = path.stat().st_size
            if size > self.SIZE_BYTES_MAX:
                return self._gap(path, read_by, InstructionGapReason.TOO_LARGE, size)
            data = path.read_bytes()
        except OSError:
            return self._gap(path, read_by, InstructionGapReason.UNREADABLE)
        if b"\x00" in data[: self.BINARY_PROBE_BYTES]:
            return self._gap(path, read_by, InstructionGapReason.BINARY)
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            return self._gap(path, read_by, InstructionGapReason.ENCODING)
        self.logger.debug("Read the instruction file %s.", self.relative(path))
        return text.replace("\r\n", "\n").replace("\r", "\n")
