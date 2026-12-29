from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.exception import (
    SEAgentWriteRefused,
    SEScratchFolderOutsideError,
)
from hscaffold.model.engine.orchestrator.worktree.scratch.scratch import ScratchArea


class ScratchSpace(ABC):
    """The throwaway area one read-only agent call works in.

    Attributes:
        project (Path): The resolved project folder.
        folder (Optional[Path]): The folder named for the agent, or None for the project itself.
        area (Optional[ScratchArea]): The area ``prepare`` made, or None before it.
        logger (Logger): The logger of the area.
    """

    def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the throwaway area of one call, without making anything.

        Args:
            project (Path): The project folder.
            folder (Optional[Path]): The folder the agent works in, relative to the project or absolute inside it.
            logger (Optional[Logger]): The logger, this module's by default.
        """
        self.project: Path = project.resolve()
        self.folder: Optional[Path] = folder
        self.area: Optional[ScratchArea] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _folder_part(self) -> Path:
        """Return the folder of the agent, relative to the project.

        Returns:
            Path: The relative folder, ``Path(".")`` for the project itself.

        Raises:
            SEScratchFolderOutsideError: If the folder is not inside the project.

        Notes:
            The folder is resolved first, so that neither ``..`` nor a symbolic link leads out of the project.
        """
        if self.folder is None:
            self.logger.debug("The agent works in the project folder.")
            return Path(".")
        target = (self.project / self.folder).resolve()
        if not target.is_relative_to(self.project):
            self.logger.error("The folder %s is not inside the project %s.", self.folder, self.project)
            raise SEScratchFolderOutsideError(
                f"The folder {str(self.folder)!r} is not inside the project {str(self.project)!r}.",
                "Name a folder inside the project.",
            )
        part = target.relative_to(self.project)
        self.logger.debug("The agent works in the folder %s of the project.", part)
        return part

    def _refuse(self, paths: Sequence[str]) -> None:
        """Refuse the changes a read-only agent made to its throwaway area.

        Args:
            paths (Sequence[str]): The relative POSIX paths that changed, in sorted order, at least one.

        Raises:
            SEAgentWriteRefused: Always.
        """
        noun = "path" if len(paths) == 1 else "paths"
        self.logger.error("A read-only agent changed %d %s, the first %r.", len(paths), noun, paths[0])
        raise SEAgentWriteRefused(
            paths,
            f"A read-only agent changed {len(paths)} {noun} of its throwaway area, the first {paths[0]!r}.",
            "Nothing was copied to the project, so check the tools of the agent.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def prepare(self) -> ScratchArea:
        """Make the area, set ``area`` and return it.

        Returns:
            ScratchArea: The area the agent works in.

        Raises:
            SEScratchFolderOutsideError: If the folder is not inside the project.
            SEScratchUnavailableError: If the area cannot be made.
        """

    @abstractmethod
    async def verify(self) -> None:
        """Refuse any change made to the area since ``prepare``.

        Raises:
            SEAgentWriteRefused: If the area changed.
            SEScratchUnavailableError: If the area was not prepared.
        """

    @abstractmethod
    async def dispose(self) -> None:
        """Remove what ``prepare`` made.

        Notes:
            It is safe after a failed or partial ``prepare``, and safe to call twice.
        """
