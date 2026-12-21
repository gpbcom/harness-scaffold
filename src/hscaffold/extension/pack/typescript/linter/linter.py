from __future__ import annotations

# Standard library imports
import fnmatch
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.typescript.settings.eslint import EslintSettingReader
from hscaffold.extension.pack.typescript.settings.prettier import PrettierSettingReader
from hscaffold.extension.pack.typescript.settings.reader import SettingReader
from hscaffold.extension.pack.typescript.settings.tsconfig import TsconfigSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnsupportedError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TypeScriptLinter:
    """Find and read the configuration files of the TypeScript pack's linter, formatter and compiler.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the pack, ``typescript``.
        PATTERNS (ClassVar[Tuple[str, ...]]): The name patterns of the configuration files.
        logger (Logger): The logger of the linter.
        readers (List[SettingReader]): The readers, tried in order.

    Notes:
        - ``PATTERNS`` holds ESLint and Prettier files that no reader parses yet: they are refused, never skipped.
    """

    PACK_ID: ClassVar[str] = "typescript"
    PATTERNS: ClassVar[Tuple[str, ...]] = (
        "eslint.config.*",
        ".eslintrc",
        ".eslintrc.*",
        ".prettierrc",
        ".prettierrc.*",
        "prettier.config.*",
        "tsconfig.json",
        "tsconfig.*.json",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the linter and its readers.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.readers: List[SettingReader] = [
            EslintSettingReader(),
            PrettierSettingReader(),
            TsconfigSettingReader(),
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def config_files(self) -> List[str]:
        """List the name patterns of the configuration files.

        Returns:
            List[str]: The patterns.
        """
        return list(self.PATTERNS)

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: The settings, or nothing when no pattern matches the file.

        Raises:
            SELanguagePackSettingsUnreadableError: When the file cannot be parsed.
            SELanguagePackSettingsUnsupportedError: When a pattern matches the file but no reader accepts it.
        """
        name = file.name
        if not any(fnmatch.fnmatchcase(name, pattern) for pattern in self.PATTERNS):
            self.logger.debug("No pattern matches %s.", name)
            return []
        for reader in self.readers:
            if reader.accepts(name):
                self.logger.debug("Reading %s with %s.", name, type(reader).__name__)
                return reader.settings_of(file)
        self.logger.error("No reader of the %s pack accepts %s.", self.PACK_ID, name)
        raise SELanguagePackSettingsUnsupportedError(
            self.PACK_ID,
            f"The file {name} has no reader in the {self.PACK_ID} pack.",
            f"Move the rules of {name} to a file the pack reads, such as eslint.config.js or .prettierrc.json.",
        )
