from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.digest.digest import FolderDigest
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchUnavailableError
from hscaffold.engine.orchestrator.worktree.scratch.scratch import ScratchSpace
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from hscaffold.model.engine.orchestrator.worktree.scratch.scratch import ScratchArea
from hscaffold.model.module.adoption.inference.digest.digest import FileDigest
from hscaffold.model.module.adoption.inference.digest.exception import SEFileDigestInvalidPath


class UnisolatedFolder(ScratchSpace):
    """A read-only call in a folder outside Git: the project folder itself, checked by digests.

    Attributes:
        project (Path): The resolved project folder.
        folder (Optional[Path]): The folder named for the agent, or None for the project itself.
        area (Optional[ScratchArea]): The area ``prepare`` made, or None before it and after ``dispose``.
        digest (FolderDigest): The digest of the whole project folder.
        before (List[FileDigest]): The digests ``prepare`` took, empty before it and after ``dispose``.
        logger (Logger): The logger of the area.
    """

    def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the area of one call that cannot be isolated, without reading anything.

        Args:
            project (Path): The project folder.
            folder (Optional[Path]): The folder the agent works in, relative to the project or absolute inside it.
            logger (Optional[Logger]): The logger, this module's by default.
        """
        super().__init__(project, folder)
        self.digest: FolderDigest = FolderDigest(self.project)
        self.before: List[FileDigest] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _snapshot(self) -> List[FileDigest]:
        """Digest the whole project, off the event loop.

        Returns:
            List[FileDigest]: The digest of each file of the project.

        Raises:
            SEScratchUnavailableError: If the project cannot be digested.
        """
        try:
            digests = await asyncio.to_thread(self.digest.snapshot)
        except (OSError, SEFileDigestInvalidPath) as error:
            self.logger.error("Cannot digest the project %s: %s.", self.project, type(error).__name__)
            raise SEScratchUnavailableError(
                f"The files of the project {str(self.project)!r} cannot be digested.",
                "Make every file of the project readable and remove backslashes from file names.",
            ) from error
        self.logger.debug("Took %d digests of the project.", len(digests))
        return digests

    ############################
    # Publicly Exposed Methods #
    ############################

    async def prepare(self) -> ScratchArea:
        """Digest the project and name it as the area the agent works in.

        Returns:
            ScratchArea: The in-place area, the project folder itself.

        Raises:
            SEScratchFolderOutsideError: If the folder is not inside the project.
            SEScratchUnavailableError: If the project cannot be digested.
        """
        workdir = self.project / self._folder_part()
        self.logger.warning("The run is not isolated: the agent works in the project %s itself.", self.project)
        self.before = await self._snapshot()
        self.area = ScratchArea(kind=ScratchKind.IN_PLACE, root=self.project, workdir=workdir, base_tree=None)
        self.logger.info("Prepared the project %s in place.", self.project)
        return self.area

    async def verify(self) -> None:
        """Refuse any change made to the project since ``prepare``.

        Raises:
            SEAgentWriteRefused: If a file of the project was added, changed or removed.
            SEScratchUnavailableError: If the area was not prepared, or the project cannot be digested again.
        """
        if self.area is None:
            self.logger.error("The project %s is verified before it is prepared.", self.project)
            raise SEScratchUnavailableError(
                "The throwaway area is verified before it is prepared.",
                "Prepare the area before the agent runs.",
            )
        changed = self.digest.changed(self.before, await self._snapshot())
        if changed:
            self._refuse(changed)
        self.logger.info("The project %s is unchanged.", self.project)

    async def dispose(self) -> None:
        """Forget the digests, removing nothing, since the project is the caller's.

        Notes:
            It is safe without ``prepare``, and safe to call twice.
        """
        self.before = []
        self.area = None
        self.logger.debug("Forgot the digests of the project %s, and removed nothing.", self.project)
