from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.module.lifecycle.override.exception import SEProposePublishError


class OverridePublish:
    """Publish a proposal as a branch and a pull request, without touching the person's working tree.

    Attributes:
        SUBJECT (ClassVar[str]): The subject of the commit and the title of the pull request.
        TEMP_PREFIX (ClassVar[str]): The start of the name of the temporary folder of the worktree.
        TREE_FOLDER (ClassVar[str]): The name of the worktree in the temporary folder.
        PUSH_ACTION (ClassVar[str]): The action of a failed commit or push.
        REQUEST_ACTION (ClassVar[str]): The action of a pull request that was not opened.
        CLONE_ACTION (ClassVar[str]): The action of a failed clone.
        git (GitProcess): The process that runs Git.
        logger (Logger): The logger of the publication.

    Notes:
        - **Nothing here merges a pull request**: merging is reserved to a person.
        - An error quotes only the type name of what failed, never a message the host or Git gave.
    """

    SUBJECT: ClassVar[str] = "Propose the override {target}"
    TEMP_PREFIX: ClassVar[str] = "hscaffold-propose-"
    TREE_FOLDER: ClassVar[str] = "tree"
    PUSH_ACTION: ClassVar[str] = "Check the Git identity and the access to the Git host, then propose again."
    REQUEST_ACTION: ClassVar[str] = "Delete the branch {branch} on the Git host if it is there, then propose again."
    CLONE_ACTION: ClassVar[str] = (
        "Check the address of the company repository and your access to it, then run it again."
    )

    def __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the publication.

        Args:
            git (Optional[GitProcess]): The process that runs Git, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failed(self, what: str, reason: str, action: str) -> SEProposePublishError:
        """Build the error of a failed publication.

        Args:
            what (str): What failed.
            reason (str): The type name of the failure, never its message.
            action (str): The action of the failure.

        Returns:
            SEProposePublishError: The error to raise.
        """
        self.logger.debug("Building the error of %s: %s.", what, reason)
        return SEProposePublishError(f"{what} failed: {reason}.", action)

    def _write(self, tree: Path, proposal: OverrideProposal) -> None:
        """Write the override at its target path in the worktree.

        Args:
            tree (Path): The worktree.
            proposal (OverrideProposal): The proposal.

        Raises:
            SEProposePublishError: If a symbolic link of the repository leads the target elsewhere.
        """
        path = tree / proposal.target
        if path.resolve() != tree.resolve() / proposal.target:
            self.logger.error("A symbolic link is on the path of %s.", proposal.target)
            raise self._failed(
                f"Writing {proposal.target}",
                "a symbolic link is on its path",
                "Replace the link in the target repository, then propose again.",
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(proposal.text.encode("utf-8"))
        self.logger.debug("Wrote %s in the temporary worktree.", proposal.target)

    async def _require_new_branch(self, checkout: Path, branch: str) -> None:
        """Refuse a branch that already exists, so that a failure only ever deletes a branch made here.

        Args:
            checkout (Path): The target checkout.
            branch (str): The branch to create.

        Raises:
            SEProposePublishError: If the branch exists, or Git cannot tell.
        """
        try:
            code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], checkout)
        except SEGitError as error:
            self.logger.error("Git could not read the branch %s: %s.", branch, type(error).__name__)
            raise self._failed(f"Reading the branch {branch}", type(error).__name__, self.PUSH_ACTION) from error
        if code == 0:
            self.logger.error("The branch %s already exists.", branch)
            raise self._failed(
                f"Creating the branch {branch}",
                "it already exists",
                "Delete the local branch once its proposal is settled, then propose again.",
            )
        self.logger.debug("The branch %s is free.", branch)

    async def _cleanup(self, checkout: Path, arguments: List[str]) -> bool:
        """Run one Git call of a cleanup, which never raises.

        Args:
            checkout (Path): The target checkout.
            arguments (List[str]): The arguments given to Git.

        Returns:
            bool: ``True`` when Git succeeded.
        """
        try:
            code, _ = await self.git.probe(arguments, checkout)
        except SEGitError as error:
            self.logger.warning("The cleanup git %s failed: %s.", arguments[0], type(error).__name__)
            return False
        self.logger.debug("The cleanup git %s exited with %d.", arguments[0], code)
        return code == 0

    async def _remove_worktree(self, checkout: Path, tree: Path) -> None:
        """Remove the temporary worktree and its entry in the checkout.

        Args:
            checkout (Path): The target checkout.
            tree (Path): The worktree.
        """
        if await self._cleanup(checkout, ["worktree", "remove", "--force", str(tree)]) or not tree.exists():
            self.logger.debug("No temporary worktree is left.")
            return
        self.logger.warning("Git did not remove the temporary worktree, so it is deleted and pruned.")
        shutil.rmtree(tree, ignore_errors=True)
        await self._cleanup(checkout, ["worktree", "prune"])

    async def _send(self, host: GitHostAdapter, proposal: OverrideProposal, description: str) -> PullRequest:
        """Push the branch and open its pull request.

        Args:
            host (GitHostAdapter): The Git host adapter of the target checkout.
            proposal (OverrideProposal): The proposal.
            description (str): The description of the pull request.

        Returns:
            PullRequest: The opened pull request.

        Raises:
            SEProposePublishError: If the host cannot push or cannot open a pull request.
        """
        branch = str(proposal.branch)
        pushed = await host.push_branch(branch)
        if isinstance(pushed, Degradation):
            self.logger.error("The Git host cannot push %s.", branch)
            raise self._failed(f"The push of {branch}", type(pushed).__name__, self.PUSH_ACTION)
        self.logger.info("Pushed %s.", branch)
        try:
            opened = await host.open_pull_request(
                branch, str(proposal.base), self.SUBJECT.format(target=proposal.target), description
            )
        except SEGitHostError as error:
            self.logger.error("No pull request was opened for %s: %s.", branch, type(error).__name__)
            raise self._failed(
                f"The pull request of {branch}", type(error).__name__, self.REQUEST_ACTION.format(branch=branch)
            ) from error
        if isinstance(opened, Degradation):
            self.logger.error("The Git host has no pull request for %s.", branch)
            raise self._failed(
                f"The pull request of {branch}", type(opened).__name__, self.REQUEST_ACTION.format(branch=branch)
            )
        self.logger.info("Opened pull request %d for %s.", opened.number, branch)
        return opened

    async def _publish_in_worktree(
        self, checkout: Path, host: GitHostAdapter, proposal: OverrideProposal, description: str
    ) -> PullRequest:
        """Commit the override in a temporary worktree, then send it.

        Args:
            checkout (Path): The target checkout.
            host (GitHostAdapter): The Git host adapter of the target checkout.
            proposal (OverrideProposal): The proposal.
            description (str): The description of the pull request.

        Returns:
            PullRequest: The opened pull request.
        """
        with TemporaryDirectory(prefix=self.TEMP_PREFIX) as folder:
            tree = Path(folder) / self.TREE_FOLDER
            try:
                start = f"refs/remotes/origin/{proposal.base}"
                await self.git.call(
                    ["worktree", "add", "--no-track", "-b", str(proposal.branch), str(tree), start], checkout
                )
                self._write(tree, proposal)
                await self.git.call(["add", "--", proposal.target], tree)
                await self.git.call(["commit", "-m", self.SUBJECT.format(target=proposal.target)], tree)
                self.logger.info("Committed %s on %s.", proposal.target, proposal.branch)
                return await self._send(host, proposal, description)
            finally:
                await self._remove_worktree(checkout, tree)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def clone(self, url: str, folder: Path) -> str:
        """Clone a repository and give its checked-out branch.

        Args:
            url (str): The address of the repository.
            folder (Path): The folder of the clone, whose parent exists and which the caller removes.

        Returns:
            str: The checked-out branch, taken as the development branch.

        Raises:
            SEProposePublishError: If the clone or the read of its branch fails.
        """
        try:
            await self.git.call(["clone", "--", url, str(folder)], folder.parent)
            branch = await self.git.call(["symbolic-ref", "--short", "HEAD"], folder)
        except SEGitError as error:
            self.logger.error("The clone failed: %s.", type(error).__name__)
            raise self._failed("The clone of the repository", type(error).__name__, self.CLONE_ACTION) from error
        self.logger.info("Cloned the repository on %s.", branch.strip())
        return branch.strip()

    async def publish(
        self, checkout: Path, host: GitHostAdapter, proposal: OverrideProposal, description: str
    ) -> PullRequest:
        """Create the branch from the development branch, commit the override, push it and open its pull request.

        Args:
            checkout (Path): The target checkout, whose working tree never changes.
            host (GitHostAdapter): The Git host adapter of the target checkout.
            proposal (OverrideProposal): A proposal to the project or the company.
            description (str): The description of the pull request.

        Returns:
            PullRequest: The opened pull request.

        Raises:
            SEProposePublishError: If the branch exists or the publication fails, with no local branch left.
        """
        branch = str(proposal.branch)
        await self._require_new_branch(checkout, branch)
        published = False
        try:
            opened = await self._publish_in_worktree(checkout, host, proposal, description)
            published = True
        except (SEGitHostError, SEGitError, OSError) as error:
            self.logger.error("The publication of %s failed: %s.", branch, type(error).__name__)
            raise self._failed(f"The publication of {branch}", type(error).__name__, self.PUSH_ACTION) from error
        finally:
            if not published:
                await self._cleanup(checkout, ["branch", "-D", branch])
        self.logger.info("Published %s.", branch)
        return opened
