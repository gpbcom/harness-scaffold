from __future__ import annotations

# Standard library imports
import fnmatch
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.python.linter.editorconfig.editorconfig import EditorConfigSettingReader
from hscaffold.extension.pack.python.linter.mypy.mypy import MypySettingReader
from hscaffold.extension.pack.python.linter.reader import PythonSettingReader
from hscaffold.extension.pack.python.linter.ruff.ruff import RuffSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnsupportedError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class PythonLinter:
    """Name the configuration files of the Python tools and read their settings.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the pack, ``python``.
        PATTERNS (ClassVar[Tuple[str, ...]]): The name patterns of the configuration files.
        readers (List[PythonSettingReader]): The readers, in the order their settings are given.
        logger (Logger): The logger of the linter.

    Notes:
        - ``pytest.ini`` is a known pattern with no reader yet, so reading it is refused.
    """

    PACK_ID: ClassVar[str] = "python"
    PATTERNS: ClassVar[Tuple[str, ...]] = (
        "pyproject.toml",
        "ruff.toml",
        ".ruff.toml",
        "mypy.ini",
        ".mypy.ini",
        "setup.cfg",
        ".editorconfig",
        "pytest.ini",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the linter with its readers.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.readers: List[PythonSettingReader] = [
            RuffSettingReader(),
            MypySettingReader(),
            EditorConfigSettingReader(),
        ]
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def config_files(self) -> List[str]:
        """List the name patterns of the tools' configuration files.

        Returns:
            List[str]: A new list of ``PATTERNS``.
        """
        return list(self.PATTERNS)

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of one configuration file.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: The settings of every reader that accepts the file, in reader order, nothing
                for a name no pattern matches.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be parsed.
            SELanguagePackSettingsUnsupportedError: If a pattern matches the name but no reader accepts it.
        """
        name = file.name
        if not any(fnmatch.fnmatchcase(name, pattern) for pattern in self.PATTERNS):
            self.logger.debug("No pattern of the %s pack matches %s.", self.PACK_ID, name)
            return []
        accepting = [reader for reader in self.readers if reader.accepts(name)]
        if not accepting:
            self.logger.error("The %s pack has no reader for %s.", self.PACK_ID, name)
            raise SELanguagePackSettingsUnsupportedError(
                self.PACK_ID,
                f"The file {name} has no reader in the {self.PACK_ID} pack.",
                f"Read the settings of {name} by hand, as no reader exists for it yet.",
            )
        settings: List[PackSetting] = []
        for reader in accepting:
            settings.extend(reader.settings_of(file))
        self.logger.info("Read %d settings of %s.", len(settings), name)
        return settings
