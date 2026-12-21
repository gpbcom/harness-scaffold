from __future__ import annotations

# Standard library imports
import configparser
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.python.linter.reader import PythonSettingReader
from hscaffold.extension.pack.python.linter.source.source import KeyLines
from hscaffold.model.extension.pack.settings.setting import PackSetting


class MypySettingReader(PythonSettingReader):
    """Read the strict mode and the boolean checks of a mypy configuration.

    Attributes:
        COMMAND (ClassVar[str]): The command that enforces the settings.
        NAMES (ClassVar[Tuple[str, ...]]): The base names of the files it reads.
        STRICT_STATEMENT (ClassVar[str]): The statement of the strict mode.
        SECTION (ClassVar[str]): The section of the INI files.
        TABLE (ClassVar[Tuple[str, ...]]): The path of mypy's table in ``pyproject.toml``.
        CHECKS (ClassVar[Tuple[str, ...]]): The boolean options that are checks, besides ``strict``.
        logger (Logger): The logger of the reader.
    """

    COMMAND: ClassVar[str] = "uv run mypy"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "mypy.ini", ".mypy.ini", "setup.cfg")
    STRICT_STATEMENT: ClassVar[str] = "Python code passes mypy in strict mode."
    SECTION: ClassVar[str] = "mypy"
    TABLE: ClassVar[Tuple[str, ...]] = ("tool", "mypy")
    CHECKS: ClassVar[Tuple[str, ...]] = (
        "check_untyped_defs",
        "disallow_any_decorated",
        "disallow_any_explicit",
        "disallow_any_generics",
        "disallow_any_unimported",
        "disallow_incomplete_defs",
        "disallow_subclassing_any",
        "disallow_untyped_calls",
        "disallow_untyped_decorators",
        "disallow_untyped_defs",
        "extra_checks",
        "no_implicit_optional",
        "no_implicit_reexport",
        "strict_equality",
        "warn_redundant_casts",
        "warn_return_any",
        "warn_unreachable",
        "warn_unused_ignores",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one reader.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _enabled(self, values: Dict[str, bool]) -> List[Tuple[str, str]]:
        """List the options that are on, ``strict`` first when it is.

        Args:
            values (Dict[str, bool]): The boolean options of the section, in file order.

        Returns:
            List[Tuple[str, str]]: The option and its statement, for each option that is on.
        """
        found: List[Tuple[str, str]] = []
        for option, on in values.items():
            if not on:
                continue
            if option == "strict":
                found.append((option, self.STRICT_STATEMENT))
            elif option in self.CHECKS:
                found.append((option, f"Mypy option {option} is on."))
        self.logger.debug("Found %d mypy options that are on.", len(found))
        return found

    def _toml_options(self, file: Path, lines: Sequence[str]) -> Dict[str, bool]:
        """Read the boolean options of the ``tool.mypy`` table.

        Args:
            file (Path): The ``pyproject.toml``.
            lines (Sequence[str]): Its lines.

        Returns:
            Dict[str, bool]: The boolean options, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file is not valid TOML.
        """
        table = self._table(self._toml(file, lines), self.TABLE)
        options = {key: value for key, value in table.items() if isinstance(value, bool)}
        self.logger.debug("Found %d boolean options in %s.", len(options), self._name(file))
        return options

    def _ini_options(self, file: Path, lines: Sequence[str]) -> Dict[str, bool]:
        """Read the boolean options of the ``mypy`` section.

        Args:
            file (Path): The INI file.
            lines (Sequence[str]): Its lines.

        Returns:
            Dict[str, bool]: The boolean options, in file order, the other values left out.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file is not valid INI.
        """
        parser = configparser.RawConfigParser()
        parser.optionxform = str  # type: ignore[assignment,method-assign]
        try:
            parser.read_string("\n".join(lines))
        except configparser.ParsingError as error:
            line = error.errors[0][0] if error.errors else 1
            self.logger.error("Cannot parse %s at line %d: invalid INI.", self._name(file), line)
            raise self._unreadable(file, line) from None
        except configparser.Error as error:
            line = getattr(error, "lineno", 1)
            self.logger.error("Cannot parse %s at line %d: invalid INI.", self._name(file), line)
            raise self._unreadable(file, line) from None
        if not parser.has_section(self.SECTION):
            return {}
        values: Dict[str, bool] = {}
        for option, text in parser.items(self.SECTION):
            word = text.strip().lower()
            if word in ("true", "yes", "on", "1"):
                values[option] = True
            elif word in ("false", "no", "off", "0"):
                values[option] = False
        return values

    ############################
    # Publicly Exposed Methods #
    ############################

    def accepts(self, name: str) -> bool:
        """Say whether this reader reads a file of this name.

        Args:
            name (str): The base name of a file.

        Returns:
            bool: ``True`` if the name is one of ``NAMES``.
        """
        return name in self.NAMES

    def settings_of(self, file: Path) -> List[PackSetting]:
        """Read the strict mode and the boolean checks that are on, with the line of each key.

        Args:
            file (Path): A ``pyproject.toml``, ``mypy.ini``, ``.mypy.ini`` or ``setup.cfg``.

        Returns:
            List[PackSetting]: One setting per option that is on, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be parsed.
        """
        lines = self._lines(file)
        toml = file.name == "pyproject.toml"
        values = self._toml_options(file, lines) if toml else self._ini_options(file, lines)
        section = ".".join(self.TABLE) if toml else self.SECTION
        keys = KeyLines(lines)
        name = self._name(file)
        settings = [
            PackSetting(
                statement=statement,
                file=name,
                line=keys.line_of(section, option),
                command=self.COMMAND,
                key=f"{section}.{option}",
                tool="mypy",
            )
            for option, statement in self._enabled(values)
        ]
        self.logger.info("Read %d mypy settings of %s.", len(settings), name)
        return settings
