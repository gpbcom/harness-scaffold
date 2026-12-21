from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class SettingReader(ABC):
    """Read the rules one kind of TypeScript configuration file makes.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the pack the readers belong to, ``typescript``.
        logger (Logger): The logger of the reader.
    """

    PACK_ID: ClassVar[str] = "typescript"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one reader.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self, file: Path) -> str:
        """Give the name a setting records for a file.

        Args:
            file (Path): The file read.

        Returns:
            str: The POSIX path of a relative file, or the base name of an absolute one.
        """
        return file.name if file.is_absolute() else file.as_posix()

    def _shown(self, key: str, value: str) -> str:
        """Choose what a statement shows of a value.

        Args:
            key (str): The key of the setting, shown instead of a value that looks like a secret.
            value (str): The value read from the file.

        Returns:
            str: The value, or the key when ``SecretText`` flags the value.
        """
        if SecretText().holds_secret(value):
            self.logger.warning("A value of %s looks like a secret and is replaced by its key.", self.PACK_ID)
            return key
        return value

    def _lines(self, file: Path) -> List[str]:
        """Read the lines of a file as UTF-8, a byte-order mark accepted.

        Args:
            file (Path): The file to read.

        Returns:
            List[str]: The lines of the file, with no line end.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be read or decoded.
        """
        try:
            lines = file.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", self._name(file), type(error).__name__)
            raise self._unreadable(file, 1) from error
        self.logger.debug("Read %d lines of %s.", len(lines), self._name(file))
        return lines

    def _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError:
        """Build the error of a file that cannot be parsed, once the caller has logged it at ERROR.

        Args:
            file (Path): The file that cannot be parsed.
            line (int): The 1-based line of the problem.

        Returns:
            SELanguagePackSettingsUnreadableError: The error to raise.
        """
        name = self._name(file)
        self.logger.debug("Building the unreadable error of %s.", name)
        return SELanguagePackSettingsUnreadableError(
            self.PACK_ID,
            f"The file {name} cannot be parsed at line {line}.",
            f"Fix the syntax of {name} at line {line}, then run the command again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def accepts(self, name: str) -> bool:
        """Say whether this reader reads a file of this name.

        Args:
            name (str): The base name of a file.

        Returns:
            bool: ``True`` if the reader reads such a file.
        """

    @abstractmethod
    def settings_of(self, file: Path) -> List[PackSetting]:
        """Read the settings of one file, in the order they appear in it.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: The settings of the file.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be parsed or read.
        """
