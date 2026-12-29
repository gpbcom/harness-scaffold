from __future__ import annotations

# Standard library imports
import asyncio
from concurrent.futures import ThreadPoolExecutor
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)


class PlainRepository:
    """The Git calls of the plain adapter: remotes, refs, branches, pushes and ancestry.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter named in every error.
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        PREFERRED_REMOTE (ClassVar[str]): The remote chosen when several are listed.
        HEADS_PREFIX (ClassVar[str]): The prefix of a branch reference.
        root (Path): The repository folder Git runs in.
        executable (str): The Git executable to run.
        logger (Logger): Logger instance.

    Notes:
        - Git never goes through a shell: every argument is one list item.
        - Only the name of a remote is logged, never its address.
    """

    ADAPTER_ID: ClassVar[str] = "plain"
    GIT_TIMEOUT_S: ClassVar[int] = 120
    PREFERRED_REMOTE: ClassVar[str] = "origin"
    HEADS_PREFIX: ClassVar[str] = "refs/heads/"

    def __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the repository.

        Args:
            root (Path): The repository folder.
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _execute(self, command: GitCommand) -> None:
        """Run one command to its end on a one-worker thread, whatever the caller's event loop.

        Args:
            command (GitCommand): The command to run.
        """
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(asyncio.run, command.execute()).result()

    def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str]:
        """Run one Git invocation and read its exit code and its output.

        Args:
            operation (str): The operation named if Git cannot run.
            arguments (List[str]): The arguments given to Git.

        Returns:
            Tuple[int, str, str]: The exit code, the standard output and the error output, decoded as UTF-8.

        Raises:
            SEGitHostUnreachableError: If Git is missing, cannot start or times out.
        """
        self.logger.debug("Running git %s in %s.", arguments[0], self.root)
        command = GitCommandFactory(self.executable, arguments, self.root, self.GIT_TIMEOUT_S).create()
        try:
            self._execute(command)
        except SEGitError as error:
            self.logger.error("Git %s did not finish for %s.", arguments[0], operation)
            raise SEGitHostUnreachableError(
                self.ADAPTER_ID,
                operation,
                "Git could not run or took too long.",
                "Check that Git is installed and that the repository answers, then try again.",
            ) from error
        exit_code = command.exit_code if command.exit_code is not None else 1
        stdout = command.stdout.decode("utf-8", errors="replace")
        stderr = command.stderr.decode("utf-8", errors="replace")
        self.logger.debug("Git %s exited with %d.", arguments[0], exit_code)
        return exit_code, stdout, stderr

    def _first_line(self, text: str) -> str:
        """Pick the first line worth quoting from Git's error output.

        Args:
            text (str): The error output.

        Returns:
            str: The first non-empty line that does not start with ``To``, without its final full stop.
        """
        lines = [line.strip() for line in text.splitlines() if line.strip() and not line.startswith("To ")]
        self.logger.debug("Git wrote %d lines of error output.", len(lines))
        return lines[0].rstrip(".") if lines else "Git gave no message"

    def _check_name(self, operation: str, branch: str, remote: str) -> None:
        """Refuse a name that is not the plain name of a branch.

        Args:
            operation (str): The operation that would use the name.
            branch (str): The name given by the caller.
            remote (str): The name of the remote.

        Raises:
            SEGitHostRefusedError: If ``git check-ref-format`` refuses ``refs/heads/<branch>``.
            SEGitHostUnreachableError: If Git cannot run.
        """
        self.logger.debug("Checking the name of branch %s for %s.", branch, operation)
        exit_code, _, _ = self._run(operation, ["check-ref-format", f"{self.HEADS_PREFIX}{branch}"])
        if exit_code != 0:
            self._refuse(operation, branch, remote, "The name is not a valid branch name")

    def _refuse(self, operation: str, branch: str, remote: str, stderr: str) -> None:
        """Log and raise the refusal of a push or a delete.

        Args:
            operation (str): The operation that failed.
            branch (str): The branch concerned.
            remote (str): The name of the remote.
            stderr (str): The error output of Git.

        Raises:
            SEGitHostRefusedError: Always, quoting the first line of Git's error output.
        """
        self._refuse_because(
            operation,
            branch,
            remote,
            f"Git refused the change of {branch} on {remote}: {self._first_line(stderr)}.",
            "Fix what Git reports, then try again.",
        )

    def _refuse_because(self, operation: str, branch: str, remote: str, cause: str, action: str) -> None:
        """Log and raise a refusal with its own cause and action.

        Args:
            operation (str): The operation that failed.
            branch (str): The branch concerned.
            remote (str): The name of the remote.
            cause (str): Why the operation is refused.
            action (str): What to do about it.

        Raises:
            SEGitHostRefusedError: Always.
        """
        self.logger.error("Git refused %s of %s on %s.", operation, branch, remote)
        raise SEGitHostRefusedError(self.ADAPTER_ID, operation, cause, action)

    def _push_leased(self, branch: str, remote: str, lease: str) -> None:
        """Push a branch only if the remote one is still at the commit the lease names.

        Args:
            branch (str): The local branch.
            remote (str): The name of the remote.
            lease (str): The commit the remote branch was at when it was read.

        Raises:
            SEGitHostRefusedError: If the push would rewrite the history, or Git refuses it.
            SEGitHostUnreachableError: If Git cannot run.
        """
        reference = f"{self.HEADS_PREFIX}{branch}"
        exit_code, _, _ = self._run("push_branch", ["merge-base", "--is-ancestor", lease, reference])
        if exit_code != 0:
            self._refuse_because(
                "push_branch",
                branch,
                remote,
                f"The push would rewrite the history of the remote branch {branch}: nothing is pushed.",
                "Build on the commit read from the remote, then push again.",
            )
        option = f"--force-with-lease={reference}:{lease}"
        arguments = ["push", option, "--set-upstream", remote, f"{reference}:{reference}"]
        exit_code, _, _ = self._run("push_branch", arguments)
        if exit_code != 0:
            self._refuse_because(
                "push_branch",
                branch,
                remote,
                f"The branch {branch} moved on the remote since it was read: nothing is overwritten.",
                "Read the branch again, then push again.",
            )
        self.logger.debug("The lease held for %s.", branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    def remote(self) -> Optional[str]:
        """Name the remote to use.

        Returns:
            Optional[str]: ``origin`` when listed, else the first name in sorted order, else ``None``.

        Raises:
            SEGitHostNotFoundError: If Git exits non-zero, as in a folder that is no repository.
            SEGitHostUnreachableError: If Git cannot run.
        """
        exit_code, stdout, _ = self._run("remote", ["remote"])
        if exit_code != 0:
            self.logger.error("Git remote exited with %d in %s.", exit_code, self.root)
            raise SEGitHostNotFoundError(
                self.ADAPTER_ID,
                "remote",
                f"The folder {self.root} is not a Git repository.",
                "Run the command inside a Git repository.",
            )
        names = sorted(line.strip() for line in stdout.splitlines() if line.strip())
        if self.PREFERRED_REMOTE in names:
            return self.PREFERRED_REMOTE
        return names[0] if names else None

    def has_ref(self, name: str) -> bool:
        """Tell whether a reference names a commit.

        Args:
            name (str): The reference.

        Returns:
            bool: ``True`` when Git resolves it.

        Raises:
            SEGitHostUnreachableError: If Git cannot run.
        """
        exit_code, _, _ = self._run("has_ref", ["rev-parse", "--verify", "--quiet", f"{name}^{{commit}}"])
        self.logger.debug("The reference %s resolves: %s.", name, exit_code == 0)
        return exit_code == 0

    def commit_of(self, name: str) -> str:
        """Read the full hash of a reference.

        Args:
            name (str): The reference.

        Returns:
            str: The full commit hash.

        Raises:
            SEGitHostNotFoundError: If the reference is unknown.
            SEGitHostUnreachableError: If Git cannot run.
        """
        exit_code, stdout, _ = self._run("commit_of", ["rev-parse", "--verify", "--quiet", f"{name}^{{commit}}"])
        if exit_code != 0 or not stdout.strip():
            self.logger.error("Git does not know the reference %s.", name)
            raise SEGitHostNotFoundError(
                self.ADAPTER_ID,
                "commit_of",
                f"The reference {name} does not exist.",
                "Check the name of the branch or of the commit, then try again.",
            )
        return stdout.strip()

    def branches(self, remote: Optional[str] = None) -> List[GitBranch]:
        """List the branches, locally or on a remote.

        Args:
            remote (Optional[str]): The remote to ask. The local branches are listed when omitted.

        Returns:
            List[GitBranch]: The branches with their commits, sorted by name.

        Raises:
            SEGitHostUnreachableError: If Git cannot run or the listing exits non-zero.
        """
        if remote is None:
            arguments = ["for-each-ref", "--format=%(objectname)\t%(refname)", self.HEADS_PREFIX]
        else:
            arguments = ["ls-remote", "--heads", remote]
        exit_code, stdout, _ = self._run("list_branches", arguments)
        if exit_code != 0:
            self.logger.error("Git could not list the branches of %s.", remote if remote else "the repository")
            raise SEGitHostUnreachableError(
                self.ADAPTER_ID,
                "list_branches",
                "Git could not list the branches.",
                "Check that the remote answers, then try again.",
            )
        found: List[GitBranch] = []
        for line in stdout.splitlines():
            commit, _, reference = line.partition("\t")
            if reference.startswith(self.HEADS_PREFIX):
                found.append(GitBranch(name=reference[len(self.HEADS_PREFIX) :], commit=commit.strip()))
        self.logger.debug("Found %d branches.", len(found))
        return sorted(found, key=lambda branch: branch.name)

    def push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch:
        """Push a branch with its upstream.

        Args:
            branch (str): The local branch.
            remote (str): The name of the remote.
            lease (Optional[str]): The commit the remote branch must still be at, no condition when ``None``.

        Returns:
            GitBranch: The branch with its commit.

        Raises:
            SEGitHostRefusedError: If Git exits non-zero, or the push with a lease would rewrite the history.
            SEGitHostUnreachableError: If Git cannot run.
        """
        self._check_name("push_branch", branch, remote)
        reference = f"{self.HEADS_PREFIX}{branch}"
        if lease is None:
            arguments = ["push", "--set-upstream", remote, f"{reference}:{reference}"]
            exit_code, _, stderr = self._run("push_branch", arguments)
            if exit_code != 0:
                self._refuse("push_branch", branch, remote, stderr)
        else:
            self._push_leased(branch, remote, lease)
        pushed = GitBranch(name=branch, commit=self.commit_of(reference))
        self.logger.info("Pushed %s to %s.", branch, remote)
        return pushed

    def delete(self, branch: str, remote: str) -> None:
        """Delete a branch on a remote.

        Args:
            branch (str): The branch to delete.
            remote (str): The name of the remote.

        Raises:
            SEGitHostRefusedError: If the name is invalid, the remote lacks the branch or Git fails.
            SEGitHostUnreachableError: If Git cannot run.
        """
        self._check_name("delete_branch", branch, remote)
        if branch not in [known.name for known in self.branches(remote)]:
            self._refuse("delete_branch", branch, remote, f"The remote has no branch {branch}")
        exit_code, _, stderr = self._run("delete_branch", ["push", remote, "--delete", f"{self.HEADS_PREFIX}{branch}"])
        if exit_code != 0:
            self._refuse("delete_branch", branch, remote, stderr)
        self.logger.info("Deleted %s on %s.", branch, remote)

    def is_ancestor(self, commit: str, of: str) -> bool:
        """Tell whether a commit is reachable from another.

        Args:
            commit (str): The commit or reference.
            of (str): The commit or reference it should be reachable from.

        Returns:
            bool: ``True`` on exit 0, ``False`` on exit 1.

        Raises:
            SEGitHostNotFoundError: If Git exits with anything else.
            SEGitHostUnreachableError: If Git cannot run.
        """
        exit_code, _, _ = self._run("is_merged", ["merge-base", "--is-ancestor", commit, of])
        if exit_code in (0, 1):
            return exit_code == 0
        self.logger.error("Git merge-base exited with %d for %s and %s.", exit_code, commit, of)
        raise SEGitHostNotFoundError(
            self.ADAPTER_ID,
            "is_merged",
            f"Git cannot compare {commit} with {of}.",
            "Check that both names exist, then try again.",
        )
