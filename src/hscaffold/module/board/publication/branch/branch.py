from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.module.board.publication.exception import SEPublicationBranchRefused


class PublicationBranch:
    """The GitFlow rule of the branch being published.

    Attributes:
        PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes a published branch may have.
        MAIN_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the branches merged into the main branch.
        SHARED_BRANCH (ClassVar[str]): The shared tickets branch, which is never published.
        root (Path): The folder of the repository.
        config (GitConfig): The ``git`` section of harness.yaml.
        git (GitProcess): The runner of Git.
        logger (Logger): The logger of the rule.
    """

    PREFIXES: ClassVar[Tuple[str, ...]] = ("feature/", "bugfix/", "release/", "hotfix/")
    MAIN_PREFIXES: ClassVar[Tuple[str, ...]] = ("release/", "hotfix/")
    SHARED_BRANCH: ClassVar[str] = "feature/tickets"

    def __init__(
        self, root: Path, config: GitConfig, git: Optional[GitProcess] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the rule for one repository.

        Args:
            root (Path): The folder of the repository.
            config (GitConfig): The ``git`` section of harness.yaml.
            git (Optional[GitProcess]): The runner of Git, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.config = config
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, branch: str) -> None:
        """Refuse a branch that must not be published.

        Args:
            branch (str): The name of the branch.

        Raises:
            SEPublicationBranchRefused: If it is a long-lived branch, the shared tickets branch, a name outside the
                GitFlow prefixes or a bare prefix.
        """
        name = branch.strip()
        reason: Optional[str] = None
        if name in (self.config.main_branch, self.config.development_branch):
            reason = "it is a long-lived branch, which changes only through pull requests"
        elif name == self.SHARED_BRANCH:
            reason = "it is the shared tickets branch"
        elif not name.startswith(self.PREFIXES):
            reason = f"its name starts with none of {', '.join(self.PREFIXES)}"
        elif name in self.PREFIXES:
            reason = "its name holds nothing after its prefix"
        if reason is not None:
            self.logger.error("The branch %s is refused: %s.", name, reason)
            raise SEPublicationBranchRefused(
                f"The branch {name!r} cannot be published: {reason}.",
                "Switch to a feature/, bugfix/, release/ or hotfix/ branch.",
            )
        self.logger.debug("The branch %s may be published.", name)

    def base(self, branch: str) -> str:
        """Give the branch that the pull request of a branch merges into.

        Args:
            branch (str): The name of the branch, which is not checked.

        Returns:
            str: The main branch for a release or a hotfix, the development branch otherwise.
        """
        base = self.config.main_branch if branch.startswith(self.MAIN_PREFIXES) else self.config.development_branch
        self.logger.debug("The base of the branch %s is %s.", branch, base)
        return base

    async def current(self) -> str:
        """Read the branch checked out in the repository.

        Returns:
            str: The name of the branch.

        Raises:
            SEPublicationBranchRefused: If Git fails, as with a detached HEAD or a folder that is no repository.
        """
        try:
            output = await self.git.call(["symbolic-ref", "--quiet", "--short", "HEAD"], self.root)
        except SEGitError as error:
            self.logger.error("No branch can be read in %s.", self.root)
            raise SEPublicationBranchRefused(
                f"No branch is checked out in {self.root}.",
                "Switch to a feature/, bugfix/, release/ or hotfix/ branch of a Git repository.",
            ) from error
        branch = output.strip()
        self.logger.debug("The branch %s is checked out.", branch)
        return branch
