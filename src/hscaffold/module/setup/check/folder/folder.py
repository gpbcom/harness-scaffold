from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional

# First-party imports
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.module.setup.exception import SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError


class FolderCheck:
    """Check that the folder of the setup holds no project, reading it and writing nothing.

    Attributes:
        IGNORED_NAMES (ClassVar[FrozenSet[str]]): The operating-system and Git entries that never count (BR-F1-04).
        INTERVIEW_NAMES (ClassVar[FrozenSet[str]]): The files an interview leaves, which never count.
        INTERVIEW_FOLDER (ClassVar[str]): The folder of the interview record, which never counts when it holds
            nothing but that record.
        logger (Logger): The logger of the check.
    """

    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({".git", ".DS_Store", "Thumbs.db"})
    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({"INTERVIEW.md", "harness.yaml"})
    INTERVIEW_FOLDER: ClassVar[str] = "docs"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _left_by_interview(self, entry: Path) -> bool:
        """Tell whether an entry is the ``docs`` folder holding nothing but the interview record.

        Args:
            entry (Path): The entry of the folder.

        Returns:
            bool: ``True`` when the entry is ``docs/`` and holds only ``INTERVIEW.md``.
        """
        if entry.name != self.INTERVIEW_FOLDER or not entry.is_dir():
            return False
        self.logger.debug("Checking whether %s holds only the interview record.", entry)
        return sorted(child.name for child in entry.iterdir()) == ["INTERVIEW.md"]

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, folder: Path) -> CheckResult:
        """Check that a folder can receive a new project.

        Args:
            folder (Path): The folder of the setup, which may not exist yet.

        Returns:
            CheckResult: The ``Folder`` result, ``ok`` and naming the folder.

        Raises:
            SESetupFolderAlreadySetUpError: If the folder holds the manifest of a finished setup.
            SESetupFolderHoldsProjectError: If the folder holds any other entry.
        """
        self.logger.debug("Checking the folder %s.", folder)
        if not folder.is_dir():
            self.logger.debug("The folder %s does not exist yet.", folder)
            return CheckResult(name="Folder", status=CheckStatus.OK, detail=f"{folder} does not exist yet")
        if (folder / ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME).exists():
            self.logger.error("The folder %s holds a finished setup.", folder)
            raise SESetupFolderAlreadySetUpError(
                f"The folder {folder} is already set up.",
                "Run `hscaffold upgrade` to bring it up to date.",
            )
        ignored = self.IGNORED_NAMES | self.INTERVIEW_NAMES
        found: List[str] = sorted(
            entry.name for entry in folder.iterdir() if entry.name not in ignored and not self._left_by_interview(entry)
        )
        if found:
            self.logger.error("The folder %s holds a project.", folder)
            raise SESetupFolderHoldsProjectError(
                f"The folder {folder} holds {found[0]}.",
                "Run `hscaffold adopt` to bring the project under the harness, or choose an empty folder.",
            )
        self.logger.info("The folder %s can receive a project.", folder)
        return CheckResult(name="Folder", status=CheckStatus.OK, detail=f"{folder} is empty")
