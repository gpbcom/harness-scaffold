from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostUnreachableError


class BranchPush:
    """Push one branch with its upstream through Git, for every Git host adapter that pushes through Git.

    Attributes:
        REMOTE (ClassVar[str]): The remote the branch is pushed to.
        EXECUTABLE (ClassVar[str]): The Git executable to run.
        TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        OPERATION (ClassVar[str]): The operation named in every error.
        adapter_id (str): The id of the adapter that pushes.
        folder (Path): The repository folder Git runs in.
        logger (Logger): Logger instance.

    Notes:
        - It never judges whether a branch is long-lived: ``GitHostAdapter.push_branch`` refuses that before it.
    """

    REMOTE: ClassVar[str] = "origin"
    EXECUTABLE: ClassVar[str] = "git"
    TIMEOUT_S: ClassVar[int] = 120
    OPERATION: ClassVar[str] = "push_branch"

    def __init__(self, adapter_id: str, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the push.

        Args:
            adapter_id (str): The id of the adapter that pushes.
            folder (Optional[Path]): The repository folder. The current folder is used when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter_id = adapter_id
        self.folder = folder if folder is not None else Path.cwd()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run(self, arguments: List[str]) -> GitCommand:
        """Run one Git invocation in the folder and return it, finished.

        Args:
            arguments (List[str]): The arguments given to Git.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        self.logger.debug("Running git %s in %s.", arguments[0], self.folder)
        command = GitCommandFactory(self.EXECUTABLE, arguments, self.folder, self.TIMEOUT_S).create()
        try:
            asyncio.run(command.execute())
        except SEWorktreeGitFailedError as error:
            self.logger.error("Git %s did not finish for %s.", arguments[0], self.adapter_id)
            raise SEGitHostUnreachableError(
                self.adapter_id,
                self.OPERATION,
                "Git could not run or took too long.",
                "Check that Git is installed and that the remote answers, then push again.",
            ) from error
        return command

    def _check(self, command: GitCommand, branch: str) -> None:
        """Raise the refusal when a Git invocation exited non-zero.

        Args:
            command (GitCommand): The finished command.
            branch (str): The branch being pushed.

        Raises:
            SEGitHostRefusedError: If the exit code is not zero, with a cause that quotes Git's last non-empty error
                line.
        """
        if command.exit_code == 0:
            return
        lines = [line.strip() for line in command.stderr.decode("utf-8", errors="replace").splitlines() if line.strip()]
        last = lines[-1] if lines else "no message"
        self.logger.error("Git %s exited with %s for branch %s.", command.sub_command, command.exit_code, branch)
        raise SEGitHostRefusedError(
            self.adapter_id,
            self.OPERATION,
            f"Git refused to push {branch}: {last}.",
            "Fix what Git reports, then push again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def push(self, branch: str) -> GitBranch:
        """Push one branch to the remote with its upstream, and read its commit.

        Args:
            branch (str): The local branch to push.

        Returns:
            GitBranch: The branch with the commit it points to.

        Raises:
            SEGitHostRefusedError: If the push or the read of the commit exits non-zero.
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        pushed = self._run(["push", "--set-upstream", self.REMOTE, branch])
        self._check(pushed, branch)
        read = self._run(["rev-parse", branch])
        self._check(read, branch)
        commit = read.stdout.decode("utf-8", errors="replace").strip()
        self.logger.info("Pushed %s at %s to %s.", branch, commit, self.REMOTE)
        return GitBranch(name=branch, commit=commit)
