from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.pack.python.linter.reader import PythonSettingReader
from hscaffold.extension.pack.python.linter.source.source import KeyLines
from hscaffold.model.extension.pack.settings.setting import PackSetting


class RuffSettingReader(PythonSettingReader):
    """Read the line length and the rule families of a Ruff configuration.

    Attributes:
        COMMAND (ClassVar[str]): The command that enforces the settings.
        NAMES (ClassVar[Tuple[str, ...]]): The base names of the files it reads.
        PYPROJECT (ClassVar[str]): The base name of the file where Ruff's table is ``tool.ruff``.
        TABLE (ClassVar[Tuple[str, ...]]): The path of Ruff's table in ``pyproject.toml``.
        SELECTS (ClassVar[Tuple[str, ...]]): The keys that list rule families.
        logger (Logger): The logger of the reader.
    """

    COMMAND: ClassVar[str] = "uv run ruff check"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "ruff.toml", ".ruff.toml")
    PYPROJECT: ClassVar[str] = "pyproject.toml"
    TABLE: ClassVar[Tuple[str, ...]] = ("tool", "ruff")
    SELECTS: ClassVar[Tuple[str, ...]] = ("select", "extend-select")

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

    def _line_of(self, keys: KeyLines, base: Sequence[str], path: Sequence[str]) -> int:
        """Find the line of a key written under a table, dotted or inline.

        Args:
            keys (KeyLines): The key finder of the file.
            base (Sequence[str]): The path of Ruff's table.
            path (Sequence[str]): The path of the key below it.

        Returns:
            int: The 1-based line, the first line when the key is not found.
        """
        for split in range(len(path) - 1, -1, -1):
            section = ".".join([*base, *path[:split]])
            line = keys.find(section, ".".join(path[split:]))
            if line is not None:
                return line
        self.logger.debug("The key %s is not found, using line 1.", ".".join(path))
        return 1

    def _families(self, setting_key: str, value: JsonValue) -> List[str]:
        """List the codes of one ``select`` value.

        Args:
            setting_key (str): The key as written, for the log.
            value (JsonValue): The value read.

        Returns:
            List[str]: The codes that are strings.
        """
        codes = [code for code in value if isinstance(code, str)] if isinstance(value, list) else []
        self.logger.debug("Found %d rule families under %s.", len(codes), setting_key)
        return codes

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
        """Read the line length and the rule families, with the line of each key.

        Args:
            file (Path): A ``pyproject.toml``, ``ruff.toml`` or ``.ruff.toml``.

        Returns:
            List[PackSetting]: The line length, then the families of ``select`` and ``extend-select`` under
                ``lint`` and at the legacy top level.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file is not valid TOML.
        """
        lines = self._lines(file)
        data = self._toml(file, lines)
        base: Tuple[str, ...] = self.TABLE if file.name == self.PYPROJECT else ()
        table = self._table(data, base)
        keys = KeyLines(lines)
        prefix = ".".join(base) + "." if base else ""
        name = self._name(file)
        settings: List[PackSetting] = []
        length = table.get("line-length")
        if isinstance(length, int) and not isinstance(length, bool):
            settings.append(
                PackSetting(
                    statement=f"Lines are at most {length} characters.",
                    file=name,
                    line=self._line_of(keys, base, ("line-length",)),
                    command=self.COMMAND,
                    key=prefix + "line-length",
                    tool="ruff",
                )
            )
        lint = self._table(table, ("lint",))
        places: List[Tuple[Tuple[str, ...], JsonValue]] = [
            (("lint", select), lint.get(select)) for select in self.SELECTS
        ]
        places += [((select,), table.get(select)) for select in self.SELECTS]
        for path, value in places:
            written = prefix + ".".join(path)
            for code in self._families(written, value):
                settings.append(
                    PackSetting(
                        statement=f"Ruff rule family {self._shown(written, code)} is enforced.",
                        file=name,
                        line=self._line_of(keys, base, path),
                        command=self.COMMAND,
                        key=written,
                        tool="ruff",
                    )
                )
        self.logger.info("Read %d Ruff settings of %s.", len(settings), name)
        return settings
