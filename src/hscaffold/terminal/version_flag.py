from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import Callable, NoReturn, Optional


class VersionFlag:
    """Print the name and version of the command line.

    Attributes:
        name (str): Name of the command line.
        version (str): Version to print.
        logger (Logger): Logger of the flag.
    """

    def __init__(self, name: str, version: str, logger: Optional[Logger] = None) -> None:
        """Create the flag.

        Args:
            name (str): Name of the command line.
            version (str): Version to print.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.name = name
        self.version = version
        self.logger = logger if logger else getLogger(__name__)

    # ------------------------------------------------------------------
    # Publicly Exposed Methods
    # ------------------------------------------------------------------

    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None:
        """Write the version to standard output and stop when the flag is given.

        Args:
            given (bool): Whether ``--version`` was given.
            stop (Callable[[], NoReturn]): Called after the line is written, to end the command.
        """
        if given:
            self.logger.info("Showing version %s of %s.", self.version, self.name)
            sys.stdout.write(f"{self.name} {self.version}\n")
            stop()
        self.logger.debug("Version flag not given.")
