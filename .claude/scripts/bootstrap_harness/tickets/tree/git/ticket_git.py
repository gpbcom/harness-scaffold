from __future__ import annotations

# Standard library imports
import os
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class TicketGit:
    """The git commands the ticket tree reads the repository with: its checkouts, branches and remote (TKT-5).

    Attributes:
        DEVELOP (str): The branch the next release is built on.
        REMOTE (str): The remote the pull requests go to.
        WORKTREE_LINE (str): How ``git worktree list --porcelain`` starts the line of one checkout.
        BRANCH_LINE (str): How it names the branch of that checkout.
        logger (Logger): Logger instance.

    Notes:
        - Every command runs with its output captured: a command of the ticket tree prints only its own result.
        - A temporary index (``GIT_INDEX_FILE``) lets the tree be read or written without touching the index the person
          or the agent sees.
    """

    DEVELOP: ClassVar[str] = "develop"
    REMOTE: ClassVar[str] = "origin"
    WORKTREE_LINE: ClassVar[str] = "worktree "
    BRANCH_LINE: ClassVar[str] = "branch refs/heads/"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the git commands.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def command(self, cwd: Path, *args: str, index: Optional[Path] = None, check: bool = True) -> Tuple[int, str]:
        """Run git in a folder and return its exit code and its standard output, stripped.

        Args:
            cwd (Path): The folder git runs in.
            *args (str): The arguments of git.
            index (Optional[Path]): A temporary index to use instead of the checkout's own.
            check (bool): Whether a failure raises.

        Returns:
            Tuple[int, str]: The exit code and the standard output.

        Raises:
            SETicketTreeError: When git is not installed, or fails while ``check`` is set.
        """
        env = dict(os.environ)
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        try:
            result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=env, check=False)
        except FileNotFoundError as error:
            self.logger.error("git is not installed.")
            raise SETicketTreeError("git is not installed.") from error
        if check and result.returncode != 0:
            self.logger.error("git %s exited with %d.", args[0] if args else "", result.returncode)
            raise SETicketTreeError(f"git {' '.join(args)} failed: {result.stderr.strip() or result.stdout.strip()}")
        return result.returncode, result.stdout.strip()

    def top_of(self, cwd: Path) -> Path:
        """Return the top of the checkout or worktree that holds a folder.

        Args:
            cwd (Path): A folder of the checkout.

        Returns:
            Path: The top of its checkout.
        """
        return Path(self.command(cwd, "rev-parse", "--show-toplevel")[1])

    def git_dir(self, top: Path) -> Path:
        """Return the git directory of a checkout or worktree.

        Args:
            top (Path): The checkout.

        Returns:
            Path: Its own git directory, resolved.
        """
        return Path(self.command(top, "rev-parse", "--absolute-git-dir")[1]).resolve()

    def common_dir(self, top: Path) -> Path:
        """Return the git directory shared by the main checkout and every worktree.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            Path: The common git directory, resolved.
        """
        self.logger.debug("Common dir: top %s.", top)
        path = Path(self.command(top, "rev-parse", "--git-common-dir")[1])
        return (path if path.is_absolute() else top / path).resolve()

    def is_linked_worktree(self, top: Path) -> bool:
        """Tell whether a checkout is a linked worktree rather than the main checkout.

        Args:
            top (Path): The checkout.

        Returns:
            bool: ``True`` for a linked worktree.
        """
        return self.git_dir(top) != self.common_dir(top)

    def main_checkout(self, top: Path) -> Path:
        """Return the top of the main checkout, the first entry of ``git worktree list``.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            Path: The main checkout.

        Raises:
            SETicketTreeError: When git lists no worktree.
        """
        for line in self.command(top, "worktree", "list", "--porcelain")[1].splitlines():
            if line.startswith(self.WORKTREE_LINE):
                return Path(line[len(self.WORKTREE_LINE) :])
        self.logger.error("git worktree list printed no worktree in %s.", top)
        raise SETicketTreeError("git worktree list printed no worktree.")

    def head(self, top: Path) -> str:
        """Return the commit ``HEAD`` points at.

        Args:
            top (Path): The checkout.

        Returns:
            str: The commit.
        """
        return self.command(top, "rev-parse", "HEAD")[1]

    def current_branch(self, top: Path) -> str:
        """Return the checked out branch.

        Args:
            top (Path): The checkout.

        Returns:
            str: The branch, or an empty string when ``HEAD`` is detached.
        """
        return self.command(top, "branch", "--show-current")[1]

    def branch_exists(self, top: Path, branch: str) -> bool:
        """Tell whether a local branch exists.

        Args:
            top (Path): A checkout of the repository.
            branch (str): The branch.

        Returns:
            bool: ``True`` when it exists.
        """
        return self.command(top, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False)[0] == 0

    def worktrees(self, top: Path) -> List[Tuple[Path, str]]:
        """Return every checkout of the repository with its branch, the main checkout first.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            List[Tuple[Path, str]]: Each checkout and its branch, empty when its ``HEAD`` is detached.
        """
        self.logger.debug("Worktrees: top %s.", top)
        found: List[Tuple[Path, str]] = []
        path: Optional[Path] = None
        for line in [*self.command(top, "worktree", "list", "--porcelain")[1].splitlines(), ""]:
            if line.startswith(self.WORKTREE_LINE):
                path = Path(line[len(self.WORKTREE_LINE) :])
            elif line.startswith("branch ") and path is not None:
                found.append((path, line[len(self.BRANCH_LINE) :]))
                path = None
            elif not line and path is not None:
                found.append((path, ""))
                path = None
        return found

    def has_remote(self, top: Path) -> bool:
        """Tell whether the repository has the remote the pull requests go to.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            bool: ``True`` when ``origin`` exists.
        """
        return self.command(top, "remote", "get-url", self.REMOTE, check=False)[0] == 0

    def is_clean(self, top: Path) -> bool:
        """Tell whether a checkout has no change to its tracked files.

        Args:
            top (Path): The checkout.

        Returns:
            bool: ``True`` when no tracked file changed.
        """
        return not self.command(top, "status", "--porcelain", "--untracked-files=no")[1]
