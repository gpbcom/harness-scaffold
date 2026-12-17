from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import Callable, Optional

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.log.mask import SecretMask


class ErrorReport:
    """Turn an SE exception of the engine into its message on stderr and its exit code.

    Attributes:
        mask (SecretMask): Mask applied to the message before it is written.
        logger (Logger): Logger of the report.
    """

    def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None:
        """Create the report.

        Args:
            mask (Optional[SecretMask]): Mask to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.mask = mask if mask is not None else SecretMask()

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, error: SEException) -> ExitCode:
        """Write the cause and the action of an exception on stderr.

        Args:
            error (SEException): The exception to report.

        Returns:
            ExitCode: The exit code of the exception.

        Notes:
            - **Only the type name and the exit code are logged, never the text.**
        """
        sys.stderr.write(self.mask.mask(error.cause) + "\n" + self.mask.mask(error.action) + "\n")
        self.logger.info("Reported %s with exit code %d.", type(error).__name__, int(error.exit_code))
        return error.exit_code

    def guard(self, application: Callable[..., None], name: str) -> ExitCode:
        """Call an application and report an SE exception it raises.

        Args:
            application (Callable[..., None]): The application, called with ``prog_name``.
            name (str): The program name.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when it returns, else the code of the exception.
        """
        self.logger.debug("Guarding the application %s.", name)
        try:
            application(prog_name=name)
        except SEException as error:
            return self.write(error)
        self.logger.debug("The application %s returned.", name)
        return ExitCode.SUCCESS
