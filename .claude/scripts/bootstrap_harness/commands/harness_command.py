from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Tuple


class HarnessCommand(ABC):
    """A command line of the harness: the class that one command file runs.

    Attributes:
        REPOSITORY (Path): The root of the repository that holds this package.
        PACKAGE_LOGGER (str): The logger under which every class of the package logs.
        LOG_LEVEL_VARIABLE (str): The environment variable that sets the level of the logs.
        DEFAULT_LOG_LEVEL (int): The level of the logs when the variable is unset or names no level.
        LOG_FORMAT (str): The format of one log line.
        HELP_OPTIONS (FrozenSet[str]): The options that ask for the usage, wherever they stand.
        logger (Logger): Logger instance.

    Notes:
        - **A command's stdout is its interface**: tests, hooks and workflows parse it. Logs only ever go to
          ``sys.stderr``, at ``WARNING`` and above unless ``HS_HARNESS_LOG_LEVEL`` names another level, so that
          what a command prints never changes with its logging.
        - The logging is configured once per process, on the package logger: a handler already there is kept.
        - Every command has ``main``, so every command subclasses this class (``AGENT.md``, "File shape"). A
          subclass writes its work in ``handle``; ``main`` configures the logging, then calls it.
        - ``REPOSITORY`` is found from this file: the command file puts its own ``.claude/scripts`` first on
          ``sys.path``, so the package, and the root found here, are always those of the checkout it runs from.
        - **A command never ignores an argument.** A command that reads its arguments by hand judges them with
          ``_refusal`` before any work: ``--help`` prints its usage, an argument it does not accept is refused.
          ``readmes.py graph --help`` once redrew every graph, for more than 8 minutes.
    """

    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[4]
    PACKAGE_LOGGER: ClassVar[str] = "bootstrap_harness"
    LOG_LEVEL_VARIABLE: ClassVar[str] = "HS_HARNESS_LOG_LEVEL"
    DEFAULT_LOG_LEVEL: ClassVar[int] = logging.WARNING
    LOG_FORMAT: ClassVar[str] = "%(levelname)s %(name)s: %(message)s"
    HELP_OPTIONS: ClassVar[FrozenSet[str]] = frozenset({"--help", "-h"})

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

    def _refused_argument(self, argv: List[str], flags: Tuple[str, ...], options: Tuple[str, ...]) -> Optional[str]:
        """Find the first argument a command does not accept.

        Args:
            argv (List[str]): The arguments to judge.
            flags (Tuple[str, ...]): The options that take no value.
            options (Tuple[str, ...]): The options that take one value, each as often as it is given.

        Returns:
            Optional[str]: The line that names the refused argument, ``None`` when every argument is accepted.

        Notes:
            - An option's value is the argument after it, and never starts with ``-``.
        """
        index = 0
        while index < len(argv):
            value = argv[index]
            if value in options:
                if index + 1 == len(argv) or argv[index + 1].startswith("-"):
                    self.logger.debug("The option %s has no value.", value)
                    return f"Missing value: {value} needs one."
                index += 2
                continue
            if value not in flags:
                self.logger.debug("The argument %r is not accepted.", value)
                return f"Unknown argument: {value!r}."
            index += 1
        self.logger.debug("Accepted %d arguments.", len(argv))
        return None

    def _refusal(
        self, argv: List[str], usage: str, flags: Tuple[str, ...] = (), options: Tuple[str, ...] = ()
    ) -> Optional[int]:
        """Answer a request for the usage, or refuse an argument the command does not accept, before any work.

        Args:
            argv (List[str]): The arguments to judge, without the action they follow, if any.
            usage (str): The usage of the command.
            flags (Tuple[str, ...]): The options that take no value.
            options (Tuple[str, ...]): The options that take one value, each as often as it is given.

        Returns:
            Optional[int]: 0 when ``--help`` or ``-h`` stands anywhere, the usage printed on stdout; 2 when an argument
                is refused, the usage and a line naming the argument printed on stderr; ``None`` when every argument
                is accepted and the command may do its work.
        """
        if self.HELP_OPTIONS & set(argv):
            self.logger.info("Printed the usage, as asked.")
            print(usage)
            return 0
        problem = self._refused_argument(argv, flags, options)
        if problem is None:
            return None
        self.logger.info("Refused the arguments: %s", problem)
        print(f"{usage}\n{problem}", file=sys.stderr)
        return 2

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
            int: The exit code of the command.
        """
        self._configure_logging()
        self.logger.debug("Running %s with %d arguments.", type(self).__name__, len(argv))
        code = self.handle(argv)
        self.logger.debug("%s ended with exit code %d.", type(self).__name__, code)
        return code
