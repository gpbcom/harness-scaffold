from __future__ import annotations

# Standard library imports
import fnmatch
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.models.language_packs.settings.setting import PackSetting
from hscaffold.packs.typescript.settings.setting_reader import SettingReader


class TsconfigSettingReader(SettingReader):
    """Read the compiler options of a ``tsconfig`` file, comments and trailing commas accepted.

    Attributes:
        COMMAND (ClassVar[str]): The command that enforces the options.
        SECTION (ClassVar[str]): The key that holds the compiler options.
        logger (Logger): The logger of the reader.
    """

    COMMAND: ClassVar[str] = "pnpm run typecheck"
    SECTION: ClassVar[str] = "compilerOptions"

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

    def _clean(self, file: Path, text: str) -> str:
        """Remove the comments and the trailing commas outside strings, keeping every line end.

        Args:
            file (Path): The file read.
            text (str): The text of the file.

        Returns:
            str: The text as plain JSON, on the same lines.

        Raises:
            SELanguagePackSettingsUnreadableError: If a block comment is not closed.
        """
        out: List[str] = []
        comma = -1
        line = 1
        index = 0
        while index < len(text):
            char = text[index]
            if char == '"':
                end = index + 1
                while end < len(text) and text[end] != '"' and text[end] != "\n":
                    end += 2 if text[end] == "\\" else 1
                out.append(text[index : end + 1])
                index = end + 1
                comma = -1
            elif text.startswith("//", index):
                end = text.find("\n", index)
                index = len(text) if end < 0 else end
            elif text.startswith("/*", index):
                end = text.find("*/", index + 2)
                if end < 0:
                    self.logger.error("Cannot parse %s at line %d: unterminated comment.", self._name(file), line)
                    raise self._unreadable(file, line)
                out.append("\n" * text.count("\n", index, end))
                line += text.count("\n", index, end)
                index = end + 2
            else:
                if char == ",":
                    comma = len(out)
                elif char in "}]" and comma >= 0:
                    out[comma] = ""
                    comma = -1
                elif not char.isspace():
                    comma = -1
                line += 1 if char == "\n" else 0
                out.append(char)
                index += 1
        return "".join(out)

    def _option_lines(self, cleaned: str) -> Dict[str, int]:
        """Find the line of each key of the compiler options.

        Args:
            cleaned (str): The plain JSON text.

        Returns:
            Dict[str, int]: The 1-based line of each key, by key.
        """
        lines: Dict[str, int] = {}
        depth = 0
        line = 1
        section_depth = 0
        pending = ""
        index = 0
        while index < len(cleaned):
            char = cleaned[index]
            if char == '"':
                end = index + 1
                while end < len(cleaned) and cleaned[end] != '"':
                    end += 2 if cleaned[end] == "\\" else 1
                rest = cleaned[end + 1 :].lstrip()
                if rest.startswith(":"):
                    key = json.loads(cleaned[index : end + 1])
                    if depth == 1 and key == self.SECTION:
                        pending = key
                    elif section_depth and depth == section_depth and key not in lines:
                        lines[key] = line
                index = end + 1
                continue
            if char in "{[":
                depth += 1
                if char == "{" and pending and depth == 2:
                    section_depth = depth
                pending = ""
            elif char in "}]":
                if depth == section_depth:
                    section_depth = 0
                depth -= 1
            elif char == "\n":
                line += 1
            index += 1
        self.logger.debug("Found the lines of %d compiler options.", len(lines))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def accepts(self, name: str) -> bool:
        """Say whether this reader reads a file of this name.

        Args:
            name (str): The base name of a file.

        Returns:
            bool: ``True`` for ``tsconfig.json`` and ``tsconfig.*.json``.
        """
        return name == "tsconfig.json" or fnmatch.fnmatchcase(name, "tsconfig.*.json")

    def settings_of(self, file: Path) -> List[PackSetting]:
        """Read each compiler option with the line of its key.

        Args:
            file (Path): The ``tsconfig`` file.

        Returns:
            List[PackSetting]: One setting per compiler option, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file is not valid JSON once cleaned.
        """
        cleaned = self._clean(file, "\n".join(self._lines(file)))
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s at line %d: invalid JSON.", self._name(file), error.lineno)
            raise self._unreadable(file, error.lineno) from error
        if not isinstance(data, dict):
            self.logger.error("Cannot parse %s at line %d: the top level is no object.", self._name(file), 1)
            raise self._unreadable(file, 1)
        options = data.get(self.SECTION)
        if not isinstance(options, dict):
            return []
        lines = self._option_lines(cleaned)
        settings = [
            PackSetting(
                statement=f"TypeScript compiler option {key} is {json.dumps(value)}.",
                file=self._name(file),
                line=lines.get(key, 1),
                command=self.COMMAND,
            )
            for key, value in options.items()
        ]
        self.logger.info("Read %d TypeScript compiler options of %s.", len(settings), self._name(file))
        return settings
