from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.extension.pack.merge.file.file import MergeableFile


class MergeableFileSet:
    """The files that tickets may change at once, which the start rule does not lock.

    Attributes:
        SECTION (ClassVar[str]): The top-level section of ``app.yaml`` that lists the files of every project.
        packs (Sequence[LanguagePack]): The language packs of the project, in order.
        app (AppConfigFile): The reader of ``app.yaml``.
        logger (Logger): The logger of the class.

    Notes:
        - The file names are data: the ``mergeable-files`` section of ``app.yaml`` and each pack's entry.
        - A pack that declares none keeps the lock on its manifest.
    """

    SECTION: ClassVar[str] = "mergeable-files"

    def __init__(
        self,
        packs: Sequence[LanguagePack],
        app: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the set.

        Args:
            packs (Sequence[LanguagePack]): The language packs of the project, in order.
            app (Optional[AppConfigFile]): The reader of ``app.yaml``, the shipped file by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs
        self.app = app if app else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, path: str) -> str:
        """Write a path with forward slashes and no trailing slash.

        Args:
            path (str): The path to write.

        Returns:
            str: The path in the form the patterns are matched against.
        """
        return path.replace("\\", "/").rstrip("/")

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self) -> List[MergeableFile]:
        """List the mergeable files: those of every project, then those of each pack.

        Returns:
            List[MergeableFile]: The entries, each kept once.

        Raises:
            SEMergeableFileInvalidPattern: When an entry of the section is not valid.

        Notes:
            - The entries of every project come first, then each pack's, in pack order.
        """
        section = self.app.find(self.SECTION)
        entries = [MergeableFile.model_validate(entry) for entry in section] if isinstance(section, list) else []
        self.logger.debug("Read %d mergeable files of every project.", len(entries))
        for pack in self.packs:
            for entry in pack.mergeable_files():
                if entry in entries:
                    self.logger.debug("Skipped the duplicate mergeable file %s.", entry.pattern)
                    continue
                entries.append(entry)
        return entries

    def match(self, path: str) -> Optional[MergeableFile]:
        """Find the first mergeable file whose pattern matches a path.

        Args:
            path (str): The path to look up, with either kind of slash.

        Returns:
            Optional[MergeableFile]: The first entry that matches, or ``None``.
        """
        text = self._normalise(path)
        for entry in self.files():
            if PurePosixPath(text).match(entry.pattern):
                self.logger.debug("The path %s is mergeable by %s.", text, entry.pattern)
                return entry
        self.logger.debug("The path %s is not mergeable.", text)
        return None

    def is_mergeable(self, path: str) -> bool:
        """Tell whether a path is a mergeable file.

        Args:
            path (str): The path to look up.

        Returns:
            bool: ``True`` when an entry matches.
        """
        return self.match(path) is not None
