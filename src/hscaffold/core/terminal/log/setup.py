from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from logging import Logger, getLogger
from typing import ClassVar, Dict, Mapping, Optional

# First-party imports
from hscaffold.core.terminal.log.mask import SecretMask


class LogSetup:
    """Logging set-up of the engine: one stderr handler on the ``hscaffold`` logger.

    Attributes:
        VARIABLE (str): Name of the environment variable that holds the level name.
        LOGGER_NAME (str): Name of the logger that is configured, never the root one.
        HANDLER_NAME (str): Name of the handler this class adds.
        FORMAT (str): Format of a log line.
        DEFAULT_LEVEL (int): Level used when the variable is unset, empty or unknown.
        LEVELS (Dict[str, int]): The level names accepted, with their levels.
        environment (Mapping[str, str]): The environment read.
        mask (SecretMask): Filter that masks the secrets in every line.
        logger (Logger): Logger of the set-up.
    """

    VARIABLE: ClassVar[str] = "HSCAFFOLD_LOG_LEVEL"
    LOGGER_NAME: ClassVar[str] = "hscaffold"
    HANDLER_NAME: ClassVar[str] = "hscaffold-stderr"
    FORMAT: ClassVar[str] = "%(levelname)s %(name)s: %(message)s"
    DEFAULT_LEVEL: ClassVar[int] = logging.WARNING
    LEVELS: ClassVar[Dict[str, int]] = {
        "CRITICAL": logging.CRITICAL,
        "DEBUG": logging.DEBUG,
        "ERROR": logging.ERROR,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
    }

    def __init__(
        self,
        environment: Optional[Mapping[str, str]] = None,
        mask: Optional[SecretMask] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the set-up.

        Args:
            environment (Optional[Mapping[str, str]]): Environment to read, ``os.environ`` when ``None``.
            mask (Optional[SecretMask]): Mask to apply, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.environment: Mapping[str, str] = os.environ if environment is None else environment
        self.mask = mask if mask is not None else SecretMask()

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self) -> str:
        """Read the level name from the variable.

        Returns:
            str: The name, stripped and upper-cased, empty when the variable is unset.
        """
        return self.environment.get(self.VARIABLE, "").strip().upper()

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_known(self) -> bool:
        """Tell whether the variable is unset, empty or names a level.

        Returns:
            bool: ``False`` when the variable names no known level.
        """
        known = not self._name() or self._name() in self.LEVELS
        self.logger.debug("The level name is known: %s.", known)
        return known

    def level(self) -> int:
        """Give the level the variable names.

        Returns:
            int: The level, ``DEFAULT_LEVEL`` when the variable is unset, empty or unknown.
        """
        level = self.LEVELS.get(self._name(), self.DEFAULT_LEVEL)
        self.logger.debug("Chose the log level %s.", logging.getLevelName(level))
        return level

    def configure(self) -> logging.Handler:
        """Put one stderr handler on the ``hscaffold`` logger.

        Returns:
            logging.Handler: The handler added.

        Notes:
            - **The warning on an unknown level never quotes the value typed.**
        """
        target = logging.getLogger(self.LOGGER_NAME)
        for old in list(target.handlers):
            if old.get_name() == self.HANDLER_NAME:
                target.removeHandler(old)
                old.close()
        target.setLevel(self.level())
        handler = logging.StreamHandler(sys.stderr)
        handler.set_name(self.HANDLER_NAME)
        handler.setFormatter(logging.Formatter(self.FORMAT))
        handler.addFilter(self.mask)
        target.addHandler(handler)
        self.logger.info("Configured the %s logger on stderr.", self.LOGGER_NAME)
        if not self.is_known():
            self.logger.warning(
                "Unknown value of %s. "  # noqa: E501
                "Kept WARNING, the names are %s.",
                self.VARIABLE,
                ", ".join(self.LEVELS),
            )
        return handler
