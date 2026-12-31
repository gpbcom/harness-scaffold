from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Optional


class RuleLayout(ABC):
    """Where and how the rules of one AI coding tool are written.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the adapter it lays out.
        PATH (ClassVar[str]): The project-scope POSIX path of the file the rules go in.
        BYTES_MAX (ClassVar[Optional[int]]): The most UTF-8 bytes the whole file may hold, ``None`` for no limit.
        SESSION_CAP_BYTES (ClassVar[Optional[int]]): The most UTF-8 bytes the tool loads at a session start, as its
            vendor documents it, ``None`` when the vendor documents no cap.
        INSTRUCTION_LINES_MAX (ClassVar[Optional[int]]): The most lines the vendor asks one instruction file to hold,
            ``None`` when it asks for no limit.
        START_MARKER (ClassVar[str]): The line opening the span the engine owns.
        END_MARKER (ClassVar[str]): The line closing the span the engine owns.
        logger (Logger): The logger of the class.

    Notes:
        - Each adapter owns its layout, as its own subclass.
        - **No file is written**: the layout only builds texts.
    """

    TOOL_ID: ClassVar[str]
    PATH: ClassVar[str]
    BYTES_MAX: ClassVar[Optional[int]] = None
    SESSION_CAP_BYTES: ClassVar[Optional[int]] = None
    INSTRUCTION_LINES_MAX: ClassVar[Optional[int]] = None
    START_MARKER: ClassVar[str] = "<!-- hscaffold:rules:start -->"
    END_MARKER: ClassVar[str] = "<!-- hscaffold:rules:end -->"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the layout.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    def _frame(self, block: str) -> str:
        """Build the whole text of a new file holding only the block.

        Args:
            block (str): The block of rules.

        Returns:
            str: The text of the new file.
        """

    ############################
    # Publicly Exposed Methods #
    ############################

    def place(self, existing: Optional[str], block: str) -> str:
        """Place the block in the existing text of the file.

        Args:
            existing (Optional[str]): The text of the file, ``None`` when it does not exist.
            block (str): The block, from the start marker line to the end marker line and a newline.

        Returns:
            str: The new text of the file.

        Notes:
            - Placing a block twice gives the same text as placing it once.
        """
        if existing is None:
            self.logger.debug("Framing a new file for %s.", self.TOOL_ID)
            return self._frame(block)
        start = existing.find(self.START_MARKER)
        end = existing.find(self.END_MARKER, start + len(self.START_MARKER)) if start >= 0 else -1
        if end >= 0:
            end += len(self.END_MARKER)
            if existing.startswith("\n", end):
                end += 1
            self.logger.debug("Replacing the marked span of %s.", self.PATH)
            return existing[:start] + block + existing[end:]
        self.logger.debug("Appending the block to %s.", self.PATH)
        return existing.rstrip("\n") + "\n\n" + block

    def fits(self, text: str) -> bool:
        """Tell whether a text is within the limit of the file.

        Args:
            text (str): The text of the file.

        Returns:
            bool: ``True`` when there is no limit or the text is within it.
        """
        return self.BYTES_MAX is None or len(text.encode("utf-8")) <= self.BYTES_MAX
