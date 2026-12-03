from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_ci.commands.models.exceptions import SECiError


class CiCommand(ABC):
    """A command line of the CI: the class that one command file of ``.github/scripts/`` runs.

    Attributes:
        REPOSITORY (Path): The root of the repository that holds this package.
        PACKAGE_LOGGER (str): The logger under which every class of the package logs.
        LOG_LEVEL_VARIABLE (str): The environment variable that sets the level of the logs.
        DEFAULT_LOG_LEVEL (int): The level of the logs when the variable is unset or names no level.
        LOG_FORMAT (str): The format of one log line.
        logger (Logger): Logger instance.

    Notes:
        - **A command's stdout is its interface**: workflows (``$GITHUB_OUTPUT``) and tests parse it. Logs only ever
          go to ``sys.stderr``, at ``WARNING`` and above unless ``HS_CI_LOG_LEVEL`` names another level, so that what
          a command prints never changes with its logging.
        - The logging is configured once per process, on the package logger: a handler already there is kept.
        - Every command has ``main``, so every command subclasses this class (``AGENT.md``, "File shape"). A
          subclass writes its work in ``handle``; ``main`` configures the logging, then calls it.
        - **An ``SECiError`` ends the command with its message on stderr and exit code 1**, as
          ``raise SystemExit(text)`` did before the scripts became classes. Any other exception is a bug and keeps its
          traceback.
        - ``bootstrap_ci`` imports neither ``bootstrap_harness`` nor anything of ``.claude/``: CI's sparse checkouts
          read only ``.github/scripts/``, so this base is the twin of ``HarnessCommand``, not a subclass of it.
        - ``REPOSITORY`` is found from this file: the command file puts its own ``.github/scripts`` first on
          ``sys.path``, so the package, and the root found here, are always those of the checkout it runs from.
    """

    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[4]
    PACKAGE_LOGGER: ClassVar[str] = "bootstrap_ci"
    LOG_LEVEL_VARIABLE: ClassVar[str] = "HS_CI_LOG_LEVEL"
    DEFAULT_LOG_LEVEL: ClassVar[int] = logging.WARNING
    LOG_FORMAT: ClassVar[str] = "%(levelname)s %(name)s: %(message)s"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _configure_logging(self) -> None:
        """Send the logs of the package to ``sys.stderr``, at the level the environment asks for, once."""
        package = getLogger(self.PACKAGE_LOGGER)
        if package.handlers:
            self.logger.debug("The logging of %s is already configured.", self.PACKAGE_LOGGER)
            return
        name = os.environ.get(self.LOG_LEVEL_VARIABLE, "").strip().upper()
        levels = logging.getLevelNamesMapping()
        level = levels.get(name, self.DEFAULT_LOG_LEVEL)
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter(self.LOG_FORMAT))
        package.addHandler(handler)
        package.setLevel(level)
        if name and name not in levels:
            self.logger.warning(
                "Unknown log level %r in %s. "  # noqa: E501
                "Logging at %s instead.",
                name,
                self.LOG_LEVEL_VARIABLE,
                logging.getLevelName(level),
            )

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def handle(self, argv: List[str]) -> int:
        """Do the work of the command, print its result to stdout and return its exit code.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: The exit code of the command.
        """

    def main(self, argv: List[str]) -> int:
        """Configure the logging, then run the command.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: The exit code of the command, 1 when it ended on an ``SECiError``.
        """
        self._configure_logging()
        self.logger.debug("Running %s with %d arguments.", type(self).__name__, len(argv))
        try:
            code = self.handle(argv)
        except SECiError as error:
            print(str(error), file=sys.stderr)
            code = 1
        self.logger.debug("%s ended with exit code %d.", type(self).__name__, code)
        return code
