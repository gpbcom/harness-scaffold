from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Tuple

# First-party imports
from bootstrap_harness.team.models.exceptions import SETeamGitError


class TeamGit:
    """The git commands the agent team's scripts run, and the folders of a checkout they read.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - **A failing git command raises ``SETeamGitError`` unless the caller asks for its exit code.** The message
          is the one the person reads on stderr, so it names the command and what git said.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the git reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def git(self, cwd: Path, *args: str, check: bool = True) -> Tuple[int, str]:
        """Run git in a folder and return its exit code and its standard output.

        Args:
            cwd (Path): The folder git runs in.
            *args (str): The arguments of git.
            check (bool): Whether a failure raises.

        Returns:
            Tuple[int, str]: The exit code and the standard output, stripped.

        Raises:
            SETeamGitError: When git is not installed, or when it fails and ``check`` is set.
        """
        try:
            result = subprocess.run(
                ["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False
            )
        except FileNotFoundError as error:
            self.logger.error("git is not installed.")
            raise SETeamGitError("git is not installed.") from error
        if check and result.returncode != 0:
            self.logger.error("git %s failed with exit code %d.", args[0] if args else "", result.returncode)
            raise SETeamGitError(f"git {' '.join(args)} failed: {result.stderr.strip() or result.stdout.strip()}")
        return result.returncode, result.stdout.strip()

    def top_of(self, cwd: Path) -> Path:
        """Return the top of the checkout or worktree that holds a folder.

        Args:
            cwd (Path): The folder.

        Returns:
            Path: The top.
        """
        return Path(self.git(cwd, "rev-parse", "--show-toplevel")[1])

    def git_dir(self, top: Path) -> Path:
        """Return the git directory of a checkout or worktree.

        Args:
            top (Path): The top of the checkout.

        Returns:
            Path: The git directory, resolved.
        """
        return Path(self.git(top, "rev-parse", "--absolute-git-dir")[1]).resolve()

    def common_dir(self, top: Path) -> Path:
        """Return the git directory shared by the main checkout and every worktree.

        Args:
            top (Path): The top of the checkout.

        Returns:
            Path: The common directory, resolved.
        """
        self.logger.debug("Return the git directory shared by the main checkout and every worktree.")
        path = Path(self.git(top, "rev-parse", "--git-common-dir")[1])
        return (path if path.is_absolute() else top / path).resolve()

    def main_checkout(self, top: Path) -> Path:
        """Return the top of the main checkout, the first entry of ``git worktree list``.

        Args:
            top (Path): The top of a checkout.

        Returns:
            Path: The main checkout.

        Raises:
            SETeamGitError: When git lists no worktree.
        """
        for line in self.git(top, "worktree", "list", "--porcelain")[1].splitlines():
            if line.startswith("worktree "):
                return Path(line[len("worktree ") :])
        self.logger.error("git worktree list printed no worktree.")
        raise SETeamGitError("git worktree list printed no worktree.")

    def branch_exists(self, top: Path, branch: str) -> bool:
        """Tell whether a local branch exists.

        Args:
            top (Path): The top of a checkout.
            branch (str): The branch.

        Returns:
            bool: Whether ``refs/heads/<branch>`` exists.
        """
        return self.git(top, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False)[0] == 0
