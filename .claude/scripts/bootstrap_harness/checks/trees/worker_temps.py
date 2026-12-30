from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.scope.repository_path import RepositoryPath


class WorkerTemps:
    """The temporary folders of the worker worktrees, beside the main checkout, never in ``/tmp`` (TKT-27, L-205).

    Attributes:
        PREFIX (str): The start of the name of a worker's temporary folder, before its worktree's name.
        SUFFIX (str): The end of the name of a worker's temporary folder.
        WORKTREES (Tuple[str, ...]): The folders of a checkout, as path parts, that hold the worker worktrees.
        logger (Logger): Logger instance.

    Notes:
        - **A worker's worktree ``<main>/.claude/worktrees/<name>`` has the temporary folder
          ``worker-<name>-tmp``** in the checks folder beside the main checkout, ``<parent>/.<main>-erp-checks/``,
          where the clean trees and their pytest files already live: on disk, never in ``/tmp`` (a tmpfs whose
          1,048,576 inodes one live pytest of a worker used up on 2026-12-30), and outside every repository, so that a
          test's folder in no repository stays in none, as under ``/tmp``.
        - The worktree is read from the path alone, without git, since the PreToolUse hook reads it before every
          command of a worker.
        - **A folder goes with its worktree**: ``TicketIntegrator.remove_worktree`` removes both, and the sweep
          removes the folder of every worktree that is gone, however it went (Claude Code's own removal, ``prune``, a
          rebase, a killed run). It never fails a run: a folder it cannot read or remove is a warning.
    """

    PREFIX: ClassVar[str] = "worker-"
    SUFFIX: ClassVar[str] = "-tmp"
    WORKTREES: ClassVar[Tuple[str, ...]] = RepositoryPath.WORKTREES

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the temporary folders of the workers.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _worktree_name(self, folder: Path) -> Optional[str]:
        """Return the name of the worktree a worker's temporary folder belongs to.

        Args:
            folder (Path): A folder of the checks folder.

        Returns:
            Optional[str]: The worktree's name, or ``None`` for a folder that is no worker's temporary folder.
        """
        name = folder.name
        if not (name.startswith(self.PREFIX) and name.endswith(self.SUFFIX)) or len(name) <= len(
            self.PREFIX + self.SUFFIX
        ):
            return None
        return name[len(self.PREFIX) : -len(self.SUFFIX)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def worktree_of(self, cwd: Path) -> Optional[Path]:
        """Return the worker worktree a folder lies in, read from its last ``.claude/worktrees/<name>`` segment.

        Args:
            cwd (Path): The absolute folder a command runs in.

        Returns:
            Optional[Path]: The worktree ``<checkout>/.claude/worktrees/<name>``, or ``None`` outside a worker worktree.
        """
        parts = cwd.parts
        size = len(self.WORKTREES)
        found = [index for index in range(len(parts) - size) if parts[index : index + size] == self.WORKTREES]
        if not found:
            self.logger.debug("%s is in no worker worktree.", cwd)
            return None
        worktree = Path(*parts[: found[-1] + size + 1])
        self.logger.debug("%s is in the worker worktree %s.", cwd, worktree.name)
        return worktree

    def folder(self, checks: Path, worktree: Path) -> Path:
        """Return the temporary folder of a worker worktree.

        Args:
            checks (Path): The checks folder beside the main checkout.
            worktree (Path): The worker worktree.

        Returns:
            Path: ``<checks>/worker-<name>-tmp``.
        """
        return checks / f"{self.PREFIX}{worktree.name}{self.SUFFIX}"

    def sweep(self, checks: Path, main: Path) -> List[Path]:
        """Remove the temporary folder of every worker worktree of a checkout that is gone, and return them.

        Args:
            checks (Path): The checks folder beside the main checkout.
            main (Path): The main checkout, whose ``.claude/worktrees/`` holds the worker worktrees.

        Returns:
            List[Path]: The folders removed.
        """
        try:
            folders = sorted(path for path in checks.glob(f"{self.PREFIX}*{self.SUFFIX}") if path.is_dir())
        except OSError as error:
            self.logger.warning("The workers' temporary folders cannot be read (%s).", type(error).__name__)
            return []
        removed: List[Path] = []
        for folder in folders:
            name = self._worktree_name(folder)
            if name is None or main.joinpath(*self.WORKTREES, name).exists():
                continue
            try:
                shutil.rmtree(folder)
            except OSError as error:
                self.logger.warning("Could not remove %s (%s).", folder.name, type(error).__name__)
                continue
            removed.append(folder)
        if removed:
            self.logger.info("Removed the temporary folders of %d gone worker worktrees.", len(removed))
        return removed
