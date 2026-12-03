from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class RepositoryPaths:
    """The files and folders of one checkout, and of ``origin/develop``, that the paths of a plan are checked against.

    Attributes:
        DEVELOP_REF (str): The branch every prerequisite of a ticket is merged into.
        SKIPPED_FOLDERS (Tuple[str, ...]): The folders a walk of a checkout without git never enters.
        root (Path): The root of the checkout.
        git (TicketGit): Runs git.
        known (Optional[Set[str]]): Every file and folder listed, relative to the root, once read.
        tails (Optional[Set[str]]): Every trailing part of a listed path (``tests/api/a.py`` of
            ``backend/devops/tests/api/a.py``), once read.
        logger (Logger): Logger instance.

    Notes:
        - **A path counts as real when it is on the disk, in the checkout's files (tracked or untracked, not ignored),
          or on ``origin/develop``.** The main checkout's branch ``feature/tickets`` may lag ``develop``, and the
          tickets running beside this one leave their files uncommitted: the check must never refuse a path that is
          there.
        - Without git (a fixture folder, TKT-24) the checkout is walked instead, without ``SKIPPED_FOLDERS``.
    """

    DEVELOP_REF: ClassVar[str] = "origin/develop"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (".git", "node_modules", ".venv", "__pycache__", "worktrees")

    def __init__(self, root: Path, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the listing of a checkout.

        Args:
            root (Path): The root of the checkout.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.git = git if git else TicketGit()
        self.known: Optional[Set[str]] = None
        self.tails: Optional[Set[str]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_files(self) -> Optional[List[str]]:
        """Return the files of the checkout and of ``origin/develop``, or ``None`` when the root is not a checkout.

        Returns:
            Optional[List[str]]: The files, relative to the root.
        """
        try:
            code, listed = self.git.command(self.root, "ls-files", "-z", "-co", "--exclude-standard", check=False)
            if code != 0:
                self.logger.debug("%s is not a git checkout: walking it.", self.root)
                return None
            files = [name for name in listed.split("\0") if name]
            code, develop = self.git.command(
                self.root, "ls-tree", "-r", "-z", "--name-only", self.DEVELOP_REF, check=False
            )
        except SETicketTreeError:
            self.logger.debug("git is not installed: walking %s.", self.root)
            return None
        if code == 0:
            files.extend(name for name in develop.split("\0") if name)
        else:
            self.logger.debug("No %s in %s: the checkout alone is read.", self.DEVELOP_REF, self.root)
        return files

    def _walked_files(self) -> List[str]:
        """Return the files under the root, without the folders of ``SKIPPED_FOLDERS``.

        Returns:
            List[str]: The files, relative to the root.
        """
        files: List[str] = []
        for folder, folders, names in os.walk(self.root):
            folders[:] = [name for name in folders if name not in self.SKIPPED_FOLDERS]
            relative = Path(folder).relative_to(self.root)
            files.extend((relative / name).as_posix() for name in names)
        self.logger.debug("Walked %d files in %s.", len(files), self.root)
        return files

    def _listing(self) -> Set[str]:
        """Read, once, every file and folder of the checkout and of ``origin/develop``, and their trailing parts.

        Returns:
            Set[str]: Every file and folder, relative to the root.
        """
        if self.known is not None:
            return self.known
        files = self._git_files()
        if files is None:
            files = self._walked_files()
        known: Set[str] = set()
        tails: Set[str] = set()
        for name in files:
            parts = name.split("/")
            for end in range(1, len(parts) + 1):
                known.add("/".join(parts[:end]))
            for start in range(1, len(parts)):
                tails.add("/".join(parts[start:]))
        self.known, self.tails = known, tails
        self.logger.debug("Listed %d files and folders in %s.", len(known), self.root)
        return known

    ############################
    # Publicly Exposed Methods #
    ############################

    def exists(self, path: str) -> bool:
        """Tell whether a path, relative to the root, is a file or a folder of the checkout or of ``origin/develop``.

        Args:
            path (str): The path, without a trailing slash.

        Returns:
            bool: ``True`` when it is there.
        """
        return path in self._listing() or (self.root / path).exists()

    def ends_a_path(self, path: str) -> bool:
        """Tell whether a path is the trailing part of a listed one, as a path relative to its package is.

        Args:
            path (str): The path, without a trailing slash.

        Returns:
            bool: ``True`` when a listed path ends with ``/<path>``.
        """
        self._listing()
        ends = self.tails is not None and path in self.tails
        self.logger.debug("%s ends a listed path: %s.", path, ends)
        return ends

    def ignored(self, path: str) -> bool:
        """Tell whether git ignores a path: a build output, a log or a secret, which no commit ever holds.

        Args:
            path (str): The path, without a trailing slash.

        Returns:
            bool: ``True`` when a ``.gitignore`` of the checkout matches it.
        """
        try:
            code, _ = self.git.command(self.root, "check-ignore", "-q", "--no-index", path, check=False)
        except SETicketTreeError:
            self.logger.debug("git is not installed: %s is not read as ignored.", path)
            return False
        return code == 0

    def roots(self) -> Set[str]:
        """Return the first folder or file of every listed path, and every entry of the root on the disk.

        Returns:
            Set[str]: The names, such as ``backend``, ``docs`` or ``.claude``.
        """
        names = {name.split("/", 1)[0] for name in self._listing()}
        if self.root.is_dir():
            names.update(entry.name for entry in self.root.iterdir() if entry.name != ".git")
        self.logger.debug("Found %d root names in %s.", len(names), self.root)
        return names
