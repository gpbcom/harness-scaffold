from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from operator import attrgetter
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.extension.pack.code.model.model import CodeModel


class DataModelCode:
    """The reader of the data models of a project's code, through the language packs.

    Attributes:
        SKIPPED (ClassVar[Tuple[str, ...]]): The folders that are never walked, with every hidden folder.
        root (Path): The folder of the project.
        logger (Logger): The logger of the reader.

    Notes:
        - It never writes a file.
        - **A file is read as UTF-8, and one that cannot be read is skipped with a warning.**
    """

    SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules")

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The folder of the project.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self) -> List[Path]:
        """List the files below the root in sorted order, without the skipped and hidden folders.

        Returns:
            List[Path]: The files.
        """
        found: List[Path] = []
        for current, folders, names in os.walk(self.root):
            folders[:] = sorted(name for name in folders if name not in self.SKIPPED and not name.startswith("."))
            found.extend(Path(current) / name for name in sorted(names))
        self.logger.debug("Walked %d files below %s.", len(found), self.root)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]:
        """Read the data models of the code.

        Args:
            packs (Sequence[LanguagePack]): The packs, each reading the files of its extensions.

        Returns:
            List[CodeModel]: The models of every pack, sorted by file then line.
        """
        files = self._files() if packs else []
        found: List[CodeModel] = []
        for pack in packs:
            extensions = tuple(pack.describe().extensions)
            for path in files:
                if path.suffix not in extensions:
                    continue
                try:
                    text = path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as error:
                    self.logger.warning("The file %s cannot be read: %s", path, type(error).__name__)
                    continue
                found.extend(pack.code_models(path.relative_to(self.root).as_posix(), text))
        found.sort(key=attrgetter("file", "line"))
        self.logger.info("Read %d data models of the code.", len(found))
        return found
