from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.board.board.exception import SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.release.definition.check.check import ReleaseDefinitionCheck
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable
from hscaffold.module.board.release.definition.page.page import ReleasePageFile
from hscaffold.module.board.release.definition.step.step import ReleaseSteps
from hscaffold.module.board.release.history.history import ReleaseHistory
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.tree.tree import SpecTree


class SpecReleaseCheck(StructuralCheck):
    """Check the releases page against the roadmap, the declared artefacts and the local tags (UC-F6-10).

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        root (Path): The project root.
        config (HarnessConfig): The validated ``harness.yaml``.
        folder (str): The specifications folder, from the root.
        logger (Logger): The logger of the check.

    Notes:
        - With no releases page, neither Git nor the roadmap is read (BR-F6-10).
        - Only the releases page, the roadmap and the local tags are read, never the Git host.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.RELEASES

    def __init__(self, root: Path, config: HarnessConfig, folder: str, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            root (Path): The project root.
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (str): The specifications folder from the root, such as ``docs/specs``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_name(self, relative: str) -> str:
        """Name the releases page in a finding.

        Args:
            relative (str): The path of the page from the root.

        Returns:
            str: The path from the specifications folder when the page is inside it, else ``relative``.
        """
        page = PurePosixPath(relative)
        inside = page.is_relative_to(self.folder)
        self.logger.debug("The releases page is inside the specifications folder: %s.", inside)
        return page.relative_to(self.folder).as_posix() if inside else relative

    def _records(self) -> List[BoardRecord]:
        """Read the records of the roadmap.

        Returns:
            List[BoardRecord]: The records, none when the roadmap is missing or malformed.
        """
        try:
            records = BoardOutline(self.root).records()
        except (SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed) as error:
            self.logger.warning("No roadmap ID is known: %s.", type(error).__name__)
            return []
        self.logger.debug("Read %d records of the roadmap.", len(records))
        return records

    def _tags(self) -> List[str]:
        """Read the local version tags.

        Returns:
            List[str]: The tags, none when Git cannot list them.
        """
        try:
            tags = asyncio.run(ReleaseHistory(self.root).tags())
        except SEGitError as error:
            self.logger.warning("No tag is known: %s.", type(error).__name__)
            return []
        self.logger.debug("Read %d local tags.", len(tags))
        return tags

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the releases page, when the project has one.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: The refusals of the page, none without a page.

        Raises:
            SESpecPageUnreadable: When the page cannot be read as UTF-8 text.
        """
        releases = ReleasePageFile(self.root, self.config)
        if not releases.exists():
            self.logger.debug("The project has no releases page.")
            return []
        try:
            rows = releases.rows()
        except SEReleaseDefinitionPageUnreadable as error:
            self.logger.error("The releases page %s cannot be read.", releases.relative())
            raise SESpecPageUnreadable(
                f"{releases.relative()} cannot be read as UTF-8 text.",
                "Restore the file as UTF-8 text.",
            ) from error
        artefacts = self.config.release.artefact_names() if self.config.release else []
        check = ReleaseDefinitionCheck(ReleaseSteps(self._records()), artefacts, self._tags())
        found = check.findings(self._page_name(releases.relative()), rows)
        self.logger.info("Found %d problems in the releases page.", len(found))
        return found
