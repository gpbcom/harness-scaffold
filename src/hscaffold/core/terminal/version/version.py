from __future__ import annotations

# Standard library imports
import sys
from importlib.metadata import version
from logging import Logger, getLogger
from typing import Callable, ClassVar, NoReturn, Optional


class PackageVersion:
    """The installed version of harness-scaffold, read and printed.

    Attributes:
        DISTRIBUTION (str): Name of the installed distribution to read.
        logger (Logger): Logger of the reader.
    """

    DISTRIBUTION: ClassVar[str] = "harness-scaffold"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> str:
        """Read the installed version of the distribution.

        Returns:
            str: The version, for example ``0.1.0.dev0``.

        Raises:
            PackageNotFoundError: When the distribution is not installed.
        """
        installed = version(self.DISTRIBUTION)
        self.logger.debug("Read version %s of %s.", installed, self.DISTRIBUTION)
        return installed

    def show(self, name: str, given: bool, stop: Callable[[], NoReturn]) -> None:
        """Write the name and the version of the command line and stop, when its flag is given.

        Args:
            name (str): Name of the command line.
            given (bool): Whether ``--version`` was given.
            stop (Callable[[], NoReturn]): Called after the line is written, to end the command.
        """
        if given:
            self.logger.info("Showing the version of %s.", name)
            sys.stdout.write(f"{name} {self.read()}\n")
            stop()
        self.logger.debug("Version flag not given.")
