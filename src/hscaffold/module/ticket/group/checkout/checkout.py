from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from shutil import copy2, copytree
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.ticket.group.exception import SETicketGroupCheckoutFailed


class TicketCheckout:
    """The worktree of one ticket, beside the main checkout, on its own branch.

    Attributes:
        FOLDER_SUFFIX (ClassVar[str]): The suffix of the folder that holds the worktrees, beside the checkout.
        BRANCH (ClassVar[str]): The form of the branch of a ticket.
        TICKETS_FOLDER (ClassVar[str]): The folder of the ticket folders, relative to the root.
        CONFIG_FILE (ClassVar[str]): The configuration file copied into the worktree.
        root (Path): The main checkout, resolved.
        ticket_id (str): The ticket the worktree is for.
        development_branch (str): The branch the ticket branch starts from.
        git (GitProcess): The runner of every Git call.
        logger (Logger): The logger of the checkout.

    Notes:
        - Nothing commits, and the main checkout's HEAD and index never move.
        - The worktree is never in the system's temporary folder.
    """

    FOLDER_SUFFIX: ClassVar[str] = "-tickets"
    BRANCH: ClassVar[str] = "feature/{ticket}"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        development_branch: str,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checkout.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket the worktree is for.
            development_branch (str): The branch the ticket branch starts from.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root.resolve()
        self.ticket_id = ticket_id
        self.development_branch = development_branch
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy_in(self, path: Path) -> None:
        """Copy the ticket folder and the configuration into the worktree when it lacks them.

        Args:
            path (Path): The worktree.
        """
        folder = Path(self.TICKETS_FOLDER) / self.ticket_id
        if (self.root / folder).is_dir() and not (path / folder).exists():
            copytree(self.root / folder, path / folder)
            self.logger.info("Copied %s into %s.", folder, path)
        config = Path(self.CONFIG_FILE)
        if (self.root / config).is_file() and not (path / config).exists():
            copy2(self.root / config, path / config)
            self.logger.info("Copied %s into %s.", config, path)

    async def _registered(self, path: Path) -> bool:
        """Tell whether Git registers the path as a worktree.

        Args:
            path (Path): The worktree to look for.

        Returns:
            bool: ``True`` when Git lists it.
        """
        listing = await self.git.call(["worktree", "list", "--porcelain"], self.root)
        lines: List[str] = listing.splitlines()
        registered = f"worktree {path}" in lines
        self.logger.debug("The worktree %s is registered: %s.", path, registered)
        return registered

    async def _exists(self, reference: str) -> bool:
        """Tell whether a Git reference exists.

        Args:
            reference (str): The full reference name.

        Returns:
            bool: ``True`` when it exists.
        """
        code, _ = await self.git.probe(["show-ref", "--verify", "--quiet", reference], self.root)
        self.logger.debug("The reference %s exists: %s.", reference, code == 0)
        return code == 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Return the folder of the worktree.

        Returns:
            Path: ``<root.parent>/<root.name>-tickets/<ticket_id>``.
        """
        return self.root.parent / f"{self.root.name}{self.FOLDER_SUFFIX}" / self.ticket_id

    def branch(self) -> str:
        """Return the branch of the ticket.

        Returns:
            str: ``feature/<ticket_id>``.
        """
        return self.BRANCH.format(ticket=self.ticket_id)

    async def create(self) -> Path:
        """Create the worktree of the ticket, or return the one that exists.

        Returns:
            Path: The worktree.

        Raises:
            SETicketGroupCheckoutFailed: If Git fails.
        """
        path = self.path()
        branch = self.branch()
        try:
            if not await self._registered(path):
                if await self._exists(f"refs/heads/{branch}"):
                    arguments = ["worktree", "add", str(path), branch]
                else:
                    remote = f"origin/{self.development_branch}"
                    base = remote if await self._exists(f"refs/remotes/{remote}") else self.development_branch
                    arguments = ["worktree", "add", "-b", branch, str(path), base]
                await self.git.call(arguments, self.root)
                self.logger.info("Created the worktree %s on %s.", path, branch)
        except SEGitError as error:
            self.logger.error("Cannot create the worktree %s: %s", path, error.cause)
            raise SETicketGroupCheckoutFailed(
                f"Cannot create the worktree of {self.ticket_id}: {error.cause}", error.action
            ) from error
        self._copy_in(path)
        return path
