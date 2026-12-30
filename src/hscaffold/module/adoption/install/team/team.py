from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Iterable, List, Optional, Sequence

# First-party imports
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind


class OwnedFileSearch:
    """The files of the chosen tools' project folders that stay the team's after an adoption (BR-F2-08).

    Attributes:
        TEAM_REASON (ClassVar[str]): The reason shown for a file that is kept as the team's.
        root (Path): The project root.
        logger (Logger): The logger of the search.

    Notes:
        - **The search only reads**: no file is changed, listed or written.
    """

    TEAM_REASON: ClassVar[str] = "kept, team-owned"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the search of one project.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(
        self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]
    ) -> List[str]:
        """List the files the harness does not generate, that no exception covers and that do not clash.

        Args:
            folders (Sequence[str]): The chosen tools' project folders, relative to the root, with ``/``.
            exceptions (Sequence[str]): The paths that need no manifest entry, personal settings files included.
            generated (Iterable[str]): The files the harness generates.
            clashes (Iterable[str]): The team's files whose name clashes with one of the harness.

        Returns:
            List[str]: The paths relative to the root, with ``/``, sorted.
        """
        found = ToolFolder(self.root, folders, [*generated, *clashes], exceptions).unmanaged()
        self.logger.info("Found %d files of the team's.", len(found))
        return found

    def changes(self, paths: Sequence[str]) -> List[FileChange]:
        """Show each of the team's files as kept.

        Args:
            paths (Sequence[str]): The files, relative to the root, with ``/``.

        Returns:
            List[FileChange]: One kept change per path, in the order given.
        """
        changes = [FileChange(path=path, kind=ChangeKind.KEPT, reason=self.TEAM_REASON) for path in paths]
        self.logger.debug("Listed %d kept files.", len(changes))
        return changes
