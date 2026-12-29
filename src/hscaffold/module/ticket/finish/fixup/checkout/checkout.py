from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.module.ticket.finish.fixup.exception import SETicketFixupNotFinished, SETicketFixupRemoteMoved
from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout


class FixupCheckout:
    """The checkout and the branch of a finished ticket, and the state of its pull request (UC-F5-13, step 2).

    Attributes:
        BRANCH (ClassVar[str]): The form of the branch of a ticket.
        REMOTE (ClassVar[str]): The remote the branch is pushed to.
        root (Path): The main checkout.
        ticket_id (str): The finished ticket.
        development_branch (str): The branch the ticket branch starts from.
        host (GitHostAdapter): The Git host adapter.
        git (GitProcess): The runner of every Git call.
        fetched (Optional[str]): The commit of the remote branch read at the fetch of ``verify``, ``None`` before.
        logger (Logger): The logger of the checkout.

    Notes:
        - Every host call runs in a thread, since some adapters start an event loop of their own.
        - **Nothing here creates a worktree, commits or pushes.**
    """

    BRANCH: ClassVar[str] = "feature/{ticket}"
    REMOTE: ClassVar[str] = "origin"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        development_branch: str,
        host: GitHostAdapter,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checkout of one finished ticket.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The finished ticket.
            development_branch (str): The branch the ticket branch starts from.
            host (GitHostAdapter): The Git host adapter.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket_id = ticket_id
        self.development_branch = development_branch
        self.host = host
        self.git = git if git else GitProcess()
        self.fetched: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _not_finished(self, reason: str, action: str) -> SETicketFixupNotFinished:
        """Build the error of a ticket that is merged or not finished.

        Args:
            reason (str): The sentence that says what shows it.
            action (str): The sentence that says what to do.

        Returns:
            SETicketFixupNotFinished: The error to raise.
        """
        self.logger.debug("Refusing the fix-up of %s: %s", self.ticket_id, reason)
        return SETicketFixupNotFinished(
            f"{self.ticket_id} is merged or not finished: {reason}",
            action,
        )

    def _remote_moved(self) -> SETicketFixupRemoteMoved:
        """Build the error of a remote branch that moved.

        Returns:
            SETicketFixupRemoteMoved: The error to raise.
        """
        branch = self.branch()
        self.logger.debug("Building the moved branch error of %s.", branch)
        return SETicketFixupRemoteMoved(
            f"The branch {branch} moved on {self.REMOTE}.",
            f"Fetch and look at what moved on {branch}.",
        )

    async def _exists(self, reference: str, checkout: Path) -> bool:
        """Tell whether a Git reference exists.

        Args:
            reference (str): The full reference name.
            checkout (Path): The folder Git runs in.

        Returns:
            bool: ``True`` when it exists.
        """
        code, _ = await self.git.probe(["show-ref", "--verify", "--quiet", reference], checkout)
        self.logger.debug("The reference %s exists: %s.", reference, code == 0)
        return code == 0

    async def _commits(self, revisions: str, checkout: Path) -> List[str]:
        """List the commits of a revision range.

        Args:
            revisions (str): The range, as ``<from>..<to>``.
            checkout (Path): The folder Git runs in.

        Returns:
            List[str]: The commits of the range, empty when there is none.
        """
        commits = (await self.git.call(["rev-list", revisions], checkout)).split()
        self.logger.debug("The range %s holds %d commits.", revisions, len(commits))
        return commits

    async def _check_branch(self, checkout: Path) -> None:
        """Refuse a branch that was never pushed, is merged, or whose remote holds commits the local one lacks.

        Args:
            checkout (Path): The folder Git runs in.

        Raises:
            SETicketFixupNotFinished: When the branch was never pushed or is merged.
            SETicketFixupRemoteMoved: When the remote branch is not an ancestor of the local one.
            SEGitError: When Git fails.
        """
        branch = self.branch()
        local = f"refs/heads/{branch}"
        remote = f"refs/remotes/{self.REMOTE}/{branch}"
        if not await self._exists(local, checkout) or not await self._exists(remote, checkout):
            self.logger.error("The branch %s of %s was never pushed.", branch, self.ticket_id)
            raise self._not_finished(f"{branch} was never pushed.", "Finish the ticket first.")
        self.fetched = (await self.git.call(["rev-parse", remote], checkout)).strip()
        development = f"refs/remotes/{self.REMOTE}/{self.development_branch}"
        if not await self._commits(f"{development}..{local}", checkout):
            self.logger.error("The branch %s is merged into %s.", branch, self.development_branch)
            raise self._not_finished(
                f"{branch} holds no commit that {self.development_branch} lacks.",
                "Start a new ticket for the fix.",
            )
        if await self._commits(f"{local}..{remote}", checkout):
            self.logger.error("The remote branch %s holds commits the local one lacks.", branch)
            raise self._remote_moved()

    ############################
    # Publicly Exposed Methods #
    ############################

    def branch(self) -> str:
        """Return the branch of the ticket.

        Returns:
            str: ``feature/<ticket_id>``.
        """
        return self.BRANCH.format(ticket=self.ticket_id)

    async def locate(self) -> Path:
        """Find the checkout that holds the branch of the ticket.

        Returns:
            Path: The ticket's own worktree when Git lists it on the ticket's branch, else the main checkout.

        Raises:
            SEGitError: When Git fails.
        """
        path = TicketCheckout(self.root, self.ticket_id, self.development_branch).path()
        listing = await self.git.call(["worktree", "list", "--porcelain"], self.root)
        held = f"branch refs/heads/{self.branch()}"
        for block in listing.split("\n\n"):
            lines = block.splitlines()
            if held in lines and Path(lines[0].removeprefix("worktree ")) == path:
                self.logger.info("Found the worktree %s of %s.", path, self.ticket_id)
                return path
        self.logger.info("%s has no worktree of its own, using %s.", self.ticket_id, self.root)
        return self.root

    async def verify(self, checkout: Path) -> Optional[PullRequest]:
        """Fetch, then check that the ticket is finished and its pull request open.

        Args:
            checkout (Path): The checkout that holds the branch.

        Returns:
            Optional[PullRequest]: The open pull request, or ``None`` when the host has no pull requests.

        Raises:
            SETicketFixupNotFinished: When the branch was never pushed, is merged, or has no open pull request.
            SETicketFixupRemoteMoved: When the remote branch holds commits the local one lacks.
            SEGitError: When Git fails.
            SEGitHostError: When the host fails.
        """
        await self.git.call(["fetch", "--prune", self.REMOTE], checkout)
        await self._check_branch(checkout)
        branch = self.branch()
        found = await asyncio.to_thread(self.host.find_pull_request, branch)
        if isinstance(found, Degradation):
            self.logger.warning("The pull request of %s cannot be checked: %s", branch, found.reason)
            return None
        if found is None or found.state is not PullRequestState.OPEN:
            self.logger.error("The branch %s has no open pull request.", branch)
            raise self._not_finished(f"{branch} has no open pull request.", "Start a new ticket for the fix.")
        self.logger.info("Pull request %d of %s is open.", found.number, branch)
        return found

    async def unmoved(self, checkout: Path) -> None:
        """Check again, just before the push, that the remote branch did not move since the fetch.

        Args:
            checkout (Path): The checkout that holds the branch.

        Raises:
            SETicketFixupRemoteMoved: When the remote branch differs from the fetched commit.
            SEGitError: When Git fails.
        """
        reference = f"refs/heads/{self.branch()}"
        listing = await self.git.call(["ls-remote", self.REMOTE, reference], checkout)
        found = next((line.split()[0] for line in listing.splitlines() if line.split()[1:] == [reference]), None)
        if found is None or found != self.fetched:
            self.logger.error("The branch %s moved since the fetch.", self.branch())
            raise self._remote_moved()
        self.logger.info("The remote branch %s did not move.", self.branch())
