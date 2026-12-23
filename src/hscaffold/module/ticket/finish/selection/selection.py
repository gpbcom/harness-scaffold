from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.git.process.process import GitProcess


class FinishSelection:
    """Select the changed files of a checkout that belong to a ticket (BR-F5-05).

    Attributes:
        root (Path): The top folder of the checkout.
        git (GitProcess): The runner of the Git calls.
        logger (Logger): The logger of the selection.
    """

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the selection of one checkout.

        Args:
            root (Path): The top folder of the checkout.
            git (Optional[GitProcess]): The runner of the Git calls, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def split(self, changed: Sequence[str], own_files: Sequence[str]) -> Tuple[List[str], List[str]]:
        """Separate the own files of a ticket from the foreign ones.

        Args:
            changed (Sequence[str]): The changed paths, relative and written with ``/``.
            own_files (Sequence[str]): The entries of the ticket, a file or a folder ending in ``/``.

        Returns:
            Tuple[List[str], List[str]]: The own paths then the foreign paths, each sorted and listed once.
        """
        files = set(own_files)
        folders = tuple(entry for entry in files if entry.endswith("/"))
        paths = set(changed)
        own = {path for path in paths if path in files or path.startswith(folders)}
        self.logger.debug("Selected %d own and %d foreign files.", len(own), len(paths - own))
        return sorted(own), sorted(paths - own)

    async def changed(self) -> List[str]:
        """List every path of the checkout that differs from ``HEAD``.

        Returns:
            List[str]: The staged, unstaged, deleted and untracked paths, relative, sorted and unique.

        Raises:
            SEGitError: If Git is missing, times out or exits with an error.

        Notes:
            - Ignored files are left out.
            - A rename gives both its new path and its source path.
        """
        raw = await self.git.call(["status", "--porcelain=v1", "-z", "--untracked-files=all"], self.root)
        records = iter(raw.split("\0"))
        paths: Set[str] = set()
        for record in records:
            if not record:
                continue
            status = record[:2]
            paths.add(record[3:])
            if "R" in status:
                paths.add(next(records))
            elif "C" in status:
                next(records)
        self.logger.info("Found %d changed files.", len(paths))
        return sorted(paths)
