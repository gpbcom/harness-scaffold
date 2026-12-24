from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.entry.entry import LinkEntry
from hscaffold.model.module.board.view.link.reading.reading import LinkReading
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class TicketLinkReader:
    """Read the branch, worktree and pull request of the tickets (UC-F6-03).

    Attributes:
        HEADS (ClassVar[str]): The prefix of the local branch references.
        UNREACHABLE_LINE (ClassVar[str]): The warning of a Git host that cannot be read.
        root (Path): The main checkout of the project.
        host (Optional[GitHostAdapter]): The Git host adapter, ``None`` when there is none.
        plain_git (bool): Whether the project has no code host.
        git (GitProcess): The Git runner.
        ticket (BranchTicket): What reads the ticket of a branch name.
        logger (Logger): The logger of the reader.

    Notes:
        - **Nothing is written**: Git is only listed and the host only read.
        - **No host answer or credential is logged**, only the type of a failure.
        - After the host first fails, it is not called again.
    """

    HEADS: ClassVar[str] = "refs/heads/"
    UNREACHABLE_LINE: ClassVar[str] = "The Git host {adapter} could not be read: the pull request cells are unknown."

    def __init__(
        self,
        root: Path,
        host: Optional[GitHostAdapter],
        plain_git: bool,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout of the project.
            host (Optional[GitHostAdapter]): The Git host adapter, ``None`` when there is none.
            plain_git (bool): Whether the project has no code host.
            git (Optional[GitProcess]): The Git runner, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.host = host
        self.plain_git = plain_git
        self.git = git if git else GitProcess()
        self.ticket = BranchTicket()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _linked_worktrees(self, listing: str) -> Dict[str, str]:
        """Read the branches of the linked worktrees from a porcelain listing.

        Args:
            listing (str): The output of ``git worktree list --porcelain``, the main checkout first.

        Returns:
            Dict[str, str]: Each branch to its worktree folder, relative to the root, written with ``/``.
        """
        base = self.root.resolve()
        found: Dict[str, str] = {}
        for record in listing.split("\n\n")[1:]:
            fields = dict(line.partition(" ")[::2] for line in record.splitlines())
            reference = fields.get("branch", "")
            if reference.startswith(self.HEADS) and "worktree" in fields:
                folder = os.path.relpath(fields["worktree"], base).replace(os.sep, "/")
                found[reference[len(self.HEADS) :]] = folder
        self.logger.debug("%d linked worktrees hold a branch.", len(found))
        return found

    def _branches_of(self, names: List[str], worktrees: Dict[str, str]) -> Dict[str, str]:
        """Choose the branch of each ticket, preferring one that has a worktree.

        Args:
            names (List[str]): The local branch names, sorted.
            worktrees (Dict[str, str]): Each branch to its linked worktree.

        Returns:
            Dict[str, str]: Each ticket id to its branch.
        """
        chosen: Dict[str, str] = {}
        for name in sorted(names, key=lambda branch: branch not in worktrees):
            ticket = self.ticket.of_branch(name)
            if ticket:
                chosen.setdefault(ticket, name)
        self.logger.debug("%d tickets have a branch.", len(chosen))
        return chosen

    async def _read_repository(self) -> Tuple[Dict[str, str], Dict[str, str]]:
        """Read the branches of the tickets and the linked worktrees through Git.

        Returns:
            Tuple[Dict[str, str], Dict[str, str]]: The branch of each ticket and the worktree of each branch, both
                empty when Git cannot read the repository.
        """
        try:
            listing = await self.git.call(["worktree", "list", "--porcelain"], self.root)
            heads = await self.git.call(["for-each-ref", "--format=%(refname:short)", self.HEADS], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot read the branches and worktrees (%s).", type(error).__name__)
            return {}, {}
        worktrees = self._linked_worktrees(listing)
        return self._branches_of(heads.splitlines(), worktrees), worktrees

    async def _read_pull_request(self, host: GitHostAdapter, branch: str, worktree: Optional[str]) -> BoardLink:
        """Read the pull request of one branch and its failed checks from the host.

        Args:
            host (GitHostAdapter): The Git host adapter.
            branch (str): The branch of the ticket.
            worktree (Optional[str]): The worktree of the branch.

        Returns:
            BoardLink: The link, its cell found, none or unknown.

        Raises:
            SEGitHostError: If the host cannot be read.
        """
        found = await asyncio.to_thread(host.find_pull_request, branch)
        if found is None:
            self.logger.debug("The branch %s has no pull request.", branch)
            return BoardLink(branch=branch, worktree=worktree)
        if isinstance(found, Degradation):
            self.logger.debug("The pull request of %s cannot be read.", branch)
            return BoardLink(branch=branch, worktree=worktree, cell=PullRequestCell.UNKNOWN)
        checks = await asyncio.to_thread(host.check_status, found.head)
        failed = 0
        if not isinstance(checks, Degradation):
            failed = sum(1 for check in checks if check.state == CheckState.FAILURE)
        self.logger.debug("The branch %s has a pull request with %d failed checks.", branch, failed)
        return BoardLink(
            branch=branch,
            worktree=worktree,
            pull_request=found.number,
            cell=PullRequestCell.FOUND,
            checks_failed=failed,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def links(self, tickets: Sequence[str]) -> LinkReading:
        """Read the link of each ticket.

        Args:
            tickets (Sequence[str]): The ticket ids.

        Returns:
            LinkReading: One link per ticket id, in their order, and the warnings.
        """
        branches, worktrees = await self._read_repository()
        links: Dict[str, BoardLink] = {}
        warnings: List[str] = []
        for ticket in tickets:
            branch = branches.get(ticket)
            if branch is None:
                links[ticket] = BoardLink()
                continue
            worktree = worktrees.get(branch)
            if self.plain_git:
                links[ticket] = BoardLink(branch=branch, worktree=worktree, cell=PullRequestCell.PLAIN_GIT)
                continue
            if self.host is None:
                links[ticket] = BoardLink(branch=branch, worktree=worktree)
                continue
            if not warnings:
                try:
                    links[ticket] = await self._read_pull_request(self.host, branch, worktree)
                    continue
                except SEGitHostError as error:
                    warnings.append(self.UNREACHABLE_LINE.format(adapter=self.host.ID))
                    self.logger.warning("%s", warnings[-1])
                    self.logger.debug("The host failed with %s.", type(error).__name__)
            links[ticket] = BoardLink(branch=branch, worktree=worktree, cell=PullRequestCell.UNKNOWN)
        self.logger.info("Read the links of %d tickets.", len(links))
        entries = [LinkEntry(roadmap_id=key, link=value) for key, value in links.items()]
        return LinkReading(entries=entries, warnings=warnings)
