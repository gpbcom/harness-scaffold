from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.pack.typescript.settings.reader import SettingReader
from hscaffold.model.extension.pack.settings.setting import PackSetting


class PrettierSettingReader(SettingReader):
    """Read the options of a Prettier configuration file, JSON or YAML.

    Attributes:
        COMMAND (ClassVar[str]): The command that enforces the options.
        NAMES (ClassVar[Tuple[str, ...]]): The base names of the files it reads.
        SKIPPED (ClassVar[Tuple[str, ...]]): The top-level keys that are no option.
        logger (Logger): The logger of the reader.
    """

    COMMAND: ClassVar[str] = "pnpm exec prettier --check ."
    NAMES: ClassVar[Tuple[str, ...]] = (".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml")
    SKIPPED: ClassVar[Tuple[str, ...]] = ("overrides", "$schema")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one reader.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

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
        """Read each top-level option of the file with the line of its key.

        Args:
            file (Path): The Prettier configuration file.

        Returns:
            List[PackSetting]: One setting per option, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be parsed, or is no mapping.
        """
        text = "\n".join(self._lines(file))
        try:
            root = yaml.compose(text, Loader=yaml.SafeLoader)
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            line = mark.line + 1 if mark else 1
            self.logger.error("Cannot parse %s at line %d: invalid YAML.", self._name(file), line)
            raise self._unreadable(file, line) from error
        if root is None:
            return []
        if not isinstance(root, yaml.MappingNode) or not isinstance(data, dict):
            self.logger.error("Cannot parse %s at line %d: the top level is no mapping.", self._name(file), 1)
            raise self._unreadable(file, 1)
        values: Dict[str, JsonValue] = {str(key): value for key, value in data.items()}
        settings: List[PackSetting] = []
        seen: List[str] = []
        for key_node, _ in root.value:
            key = str(key_node.value)
            if key in self.SKIPPED or key in seen:
                continue
            seen.append(key)
            self.logger.debug("Found Prettier option at line %d.", key_node.start_mark.line + 1)
            value = self._shown(key, json.dumps(values.get(key), default=str))
            settings.append(
                PackSetting(
                    statement=f"Prettier option {key} is {value}.",
                    file=self._name(file),
                    line=key_node.start_mark.line + 1,
                    command=self.COMMAND,
                    key=key,
                    tool="prettier",
                )
            )
        self.logger.info("Read %d Prettier options of %s.", len(settings), self._name(file))
        return settings
