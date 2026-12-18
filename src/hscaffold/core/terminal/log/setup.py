from __future__ import annotations

# Standard library imports
import logging
import logging.config
import os
from logging import Logger, getLogger
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import ClassVar, Dict, Mapping, Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
import hscaffold
from hscaffold.core.exception import SEError
from hscaffold.core.terminal.log.mask import SecretMask


class LogSetup:
    """Logging set-up of the engine, from ``conf/logger.yaml``: console on stderr and a rotating file.

    Attributes:
        VARIABLE (str): Name of the environment variable that holds the level name.
        LOGGER_NAME (str): Name of the logger that is configured, never the root one.
        CONFIG_FILE (str): Name of the logging configuration, in the ``conf`` folder of the package.
        LOG_FOLDER_VARIABLE (str): Name of the environment variable that holds the user's state folder.
        CONSOLE_NAME (str): Name of the console handler in the configuration.
        FILE_NAME (str): Name of the file handler in the configuration.
        LOG_FILE (str): Name of the log file.
        DEFAULT_LEVEL (int): Level used when the variable is unset, empty or unknown.
        LEVELS (Dict[str, int]): The level names accepted, with their levels.
        environment (Mapping[str, str]): The environment read.
        mask (SecretMask): Filter that masks the secrets in every line.
        logger (Logger): Logger of the set-up.
    """

    VARIABLE: ClassVar[str] = "HSCAFFOLD_LOG_LEVEL"
    LOGGER_NAME: ClassVar[str] = "hscaffold"
    CONFIG_FILE: ClassVar[str] = "logger.yaml"
    LOG_FOLDER_VARIABLE: ClassVar[str] = "XDG_STATE_HOME"
    CONSOLE_NAME: ClassVar[str] = "console"
    FILE_NAME: ClassVar[str] = "file"
    LOG_FILE: ClassVar[str] = "hscaffold.log"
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

    def _log_file(self) -> Path:
        """Give the log file, in the user's state folder and never in the working folder.

        Returns:
            Path: ``<state>/hscaffold/logs/hscaffold.log``, the state folder being ``XDG_STATE_HOME`` or
                ``~/.local/state``.
        """
        return (
            Path(self.environment.get(self.LOG_FOLDER_VARIABLE, "").strip() or Path.home() / ".local" / "state")
            / "hscaffold"
            / "logs"
            / self.LOG_FILE
        )

    def _config(self) -> Dict[str, JsonValue]:
        """Read the logging configuration of the package.

        Returns:
            Dict[str, JsonValue]: The content of ``conf/logger.yaml``.
        """
        path = Path(hscaffold.__file__).resolve().parent / "conf" / self.CONFIG_FILE
        with path.open(encoding="utf-8") as stream:
            config: Dict[str, JsonValue] = yaml.safe_load(stream)
        self.logger.debug("Read the logging configuration %s.", self.CONFIG_FILE)
        return config

    def _find(self, name: str) -> Optional[logging.Handler]:
        """Find a handler of the ``hscaffold`` logger by the name the configuration gives it.

        Args:
            name (str): The handler's name.

        Returns:
            Optional[logging.Handler]: The handler, ``None`` when there is none.
        """
        for handler in logging.getLogger(self.LOGGER_NAME).handlers:
            if handler.get_name() == name:
                return handler
        self.logger.debug("The %s logger has no handler %s.", self.LOGGER_NAME, name)
        return None

    def _share_mask(self, handler: logging.Handler) -> None:
        """Replace the mask the configuration built by the one given to the constructor.

        Args:
            handler (logging.Handler): The handler to change.
        """
        for old in [item for item in handler.filters if isinstance(item, SecretMask)]:
            handler.removeFilter(old)
        handler.addFilter(self.mask)
        self.logger.debug("Put the shared mask on the handler %s.", handler.get_name())

    def _place_file(self, handler: RotatingFileHandler) -> bool:
        """Point the file handler to the user's log folder and create the folder.

        Args:
            handler (RotatingFileHandler): The file handler, whose file is not opened yet.

        Returns:
            bool: ``False`` when the folder cannot be created, the handler is then removed.
        """
        path = self._log_file()
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            logging.getLogger(self.LOGGER_NAME).removeHandler(handler)
            handler.close()
            self.logger.warning("Cannot create the log folder, the file log is off (%s).", type(error).__name__)
            return False
        handler.baseFilename = str(path)
        self.logger.debug("The log file is in the user's log folder.")
        return True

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
        """Apply ``conf/logger.yaml``: console on stderr and a rotating file in the user's log folder.

        Returns:
            logging.Handler: The console handler.

        Raises:
            SEError: When the configuration has no console handler.

        Notes:
            - **The warning on an unknown level never quotes the value typed.**
            - A log folder that cannot be created leaves the console alone, with one warning.
        """
        level = self.level()
        logging.config.dictConfig(self._config())
        console = self._find(self.CONSOLE_NAME)
        if console is None:
            self.logger.error("The logging configuration has no console handler.")
            raise SEError(
                f"{self.CONFIG_FILE} has no console handler.",
                "Reinstall hscaffold.",
            )
        console.setLevel(level)
        file_handler = self._find(self.FILE_NAME)
        placed = isinstance(file_handler, RotatingFileHandler) and self._place_file(file_handler)
        self._share_mask(console)
        if placed and file_handler is not None:
            self._share_mask(file_handler)
        self.logger.info("Configured the %s logger from %s.", self.LOGGER_NAME, self.CONFIG_FILE)
        if not self.is_known():
            self.logger.warning(
                "Unknown value of %s. "  # noqa: E501
                "Kept WARNING, the names are %s.",
                self.VARIABLE,
                ", ".join(self.LEVELS),
            )
        return console
