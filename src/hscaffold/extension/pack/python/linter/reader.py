from __future__ import annotations

# Standard library imports
import re
import tomllib
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class PythonSettingReader(ABC):
    """Read the rules one kind of Python configuration file makes.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the pack the readers belong to, ``python``.
        TOML_LINE (ClassVar[re.Pattern[str]]): The pattern of the line a TOML error message gives.
        logger (Logger): The logger of the reader.
    """

    PACK_ID: ClassVar[str] = "python"
    TOML_LINE: ClassVar[re.Pattern[str]] = re.compile(r"\(at line (\d+), column \d+\)")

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

    def _shown(self, key: str, value: str) -> str:
        """Give the text a statement shows for a value, the key when the value looks like a secret.

        Args:
            key (str): The key that holds the value.
            value (str): The value.

        Returns:
            str: The value, or the key when ``SecretText`` finds a secret in it.
        """
        if SecretText().holds_secret(value):
            self.logger.debug("The value of %s looks like a secret, so the key is shown.", key)
            return key
        return value

    def _toml_line(self, error: tomllib.TOMLDecodeError) -> int:
        """Find the line of a TOML syntax error, from its ``lineno`` or from its message.

        Args:
            error (tomllib.TOMLDecodeError): The error.

        Returns:
            int: The 1-based line, ``1`` when the error gives none.
        """
        lineno = getattr(error, "lineno", None)
        if isinstance(lineno, int):
            return lineno
        match = self.TOML_LINE.search(str(error))
        self.logger.debug("The TOML error message %s a line.", "gives" if match else "gives no")
        return int(match.group(1)) if match else 1

    def _toml(self, file: Path, lines: Sequence[str]) -> Dict[str, JsonValue]:
        """Parse the lines of a TOML file.

        Args:
            file (Path): The file, for the error.
            lines (Sequence[str]): Its lines.

        Returns:
            Dict[str, JsonValue]: The parsed document.

        Raises:
            SELanguagePackSettingsUnreadableError: If the text is not valid TOML.
        """
        try:
            data: Dict[str, JsonValue] = tomllib.loads("\n".join(lines))
        except tomllib.TOMLDecodeError as error:
            line = self._toml_line(error)
            self.logger.error("Cannot parse %s at line %d: invalid TOML.", self._name(file), line)
            raise self._unreadable(file, line) from None
        return data

    def _table(self, data: Dict[str, JsonValue], path: Sequence[str]) -> Dict[str, JsonValue]:
        """Walk down nested tables.

        Args:
            data (Dict[str, JsonValue]): The document.
            path (Sequence[str]): The keys to follow.

        Returns:
            Dict[str, JsonValue]: The table at the path, empty when a step is missing or is no table.
        """
        current: JsonValue = data
        for step in path:
            if not isinstance(current, dict):
                return {}
            current = current.get(step)
        found = current if isinstance(current, dict) else {}
        self.logger.debug("The table %s holds %d keys.", ".".join(path), len(found))
        return found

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
