from __future__ import annotations

# Standard library imports
import fnmatch
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.python.linter.reader import PythonSettingReader
from hscaffold.model.extension.pack.settings.setting import PackSetting


class EditorConfigSettingReader(PythonSettingReader):
    """Read the line length of the sections of an ``.editorconfig`` that cover Python files.

    Attributes:
        NAMES (ClassVar[Tuple[str, ...]]): The base names of the files it reads.
        SAMPLES (ClassVar[Tuple[str, ...]]): The file names a glob must match to cover Python files.
        BRACES (ClassVar[re.Pattern[str]]): The pattern of a brace group of a glob.
        logger (Logger): The logger of the reader.
    """

    NAMES: ClassVar[Tuple[str, ...]] = (".editorconfig",)
    SAMPLES: ClassVar[Tuple[str, ...]] = ("module.py", "module.pyi")
    BRACES: ClassVar[re.Pattern[str]] = re.compile(r"\{([^{}]*)\}")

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

    def _expand(self, glob: str) -> List[str]:
        """Expand the brace groups of a glob into plain globs.

        Args:
            glob (str): The glob of a section.

        Returns:
            List[str]: One glob per choice of each group.
        """
        match = self.BRACES.search(glob)
        if not match:
            return [glob]
        expanded: List[str] = []
        for choice in match.group(1).split(","):
            expanded.extend(self._expand(glob[: match.start()] + choice + glob[match.end() :]))
        self.logger.debug("Expanded the glob %s into %d globs.", glob, len(expanded))
        return expanded

    def _covers_python(self, glob: str) -> bool:
        """Say whether a glob covers Python files.

        Args:
            glob (str): The glob of a section.

        Returns:
            bool: ``True`` if one of its plain globs matches a ``.py`` or ``.pyi`` file.
        """
        covers = any(fnmatch.fnmatchcase(sample, plain) for plain in self._expand(glob) for sample in self.SAMPLES)
        self.logger.debug("The glob %s %s Python files.", glob, "covers" if covers else "misses")
        return covers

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
        """Read the line length of each section that covers Python files.

        Args:
            file (Path): An ``.editorconfig``.

        Returns:
            List[PackSetting]: One setting per ``max_line_length`` given as a number, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be read.
        """
        settings: List[PackSetting] = []
        section = ""
        for number, text in enumerate(self._lines(file), start=1):
            stripped = text.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                section = stripped[1:-1].strip()
                continue
            key, separator, value = stripped.partition("=")
            if not separator or key.strip().lower() != "max_line_length" or not section:
                continue
            if value.strip().isdigit() and self._covers_python(section):
                settings.append(
                    PackSetting(
                        statement=f"Lines are at most {int(value.strip())} characters.",
                        file=self._name(file),
                        line=number,
                        key=f"[{section}].max_line_length",
                        tool="editorconfig",
                    )
                )
        self.logger.info("Read %d EditorConfig settings of %s.", len(settings), self._name(file))
        return settings
