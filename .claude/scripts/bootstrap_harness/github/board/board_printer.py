from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import Optional, TextIO


class BoardPrinter:
    """What ``board.py`` tells the person while it works: one line at a time, flushed at once.

    Attributes:
        stdout (Optional[TextIO]): Where the lines go, ``sys.stdout`` when it is ``None``.
        logger (Logger): Logger instance.

    Notes:
        - Only a command prints, so the classes that call GitHub write their progress through this one.
        - A line is flushed when it is written, so that a long bootstrap shows its steps as they happen.
    """

    def __init__(self, stdout: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None:
        """Create the printer.

        Args:
            stdout (Optional[TextIO]): Where the lines go. Defaults to ``sys.stdout``.
            logger (Optional[Logger]): Logger instance.
        """
        self.stdout = stdout
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def out(self, line: str) -> None:
        """Write one line to standard output and flush it.

        Args:
            line (str): The line, without its newline.
        """
        stream = self.stdout if self.stdout else sys.stdout
        stream.write(f"{line}\n")
        stream.flush()
        self.logger.debug("Wrote a line of %d characters.", len(line))
