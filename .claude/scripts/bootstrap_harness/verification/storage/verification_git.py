from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.verification.models.exceptions import SEVerificationError


class VerificationGit:
    """The read-only git questions a verification asks about a checkout and its commits.

    Attributes:
        FULL_COMMIT (re.Pattern[str]): A full 40 character commit identifier.
        logger (Logger): Logger instance.
    """

    FULL_COMMIT: ClassVar[re.Pattern[str]] = re.compile(r"^[0-9a-fA-F]{40}$")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def git(self, top: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """Run git in a folder and return the finished process, whatever its exit code.

        Args:
            top (Path): The folder.
            *args (str): The arguments of git.

        Returns:
            subprocess.CompletedProcess[str]: The process.
        """
        return subprocess.run(
            ["git", "-c", "core.quotepath=false", *args], cwd=top, capture_output=True, text=True, encoding="utf-8"
        )

    def lines(self, top: Path, *args: str) -> List[str]:
        """Return the non-empty lines git prints, or none when it fails.

        Args:
            top (Path): The folder.
            *args (str): The arguments of git.

        Returns:
            List[str]: The lines.
        """
        done = self.git(top, *args)
        found = [line for line in done.stdout.splitlines() if line.strip()] if done.returncode == 0 else []
        self.logger.debug("Git printed %d lines, with exit code %d.", len(found), done.returncode)
        return found

    def top_of(self, cwd: Path) -> Path:
        """Return the root of the working tree that holds a folder.

        Args:
            cwd (Path): The folder.

        Returns:
            Path: The root.

        Raises:
            SEVerificationError: When the folder is not in a git working tree.
        """
        done = self.git(cwd, "rev-parse", "--show-toplevel")
        if done.returncode != 0:
            refusal = SEVerificationError("The current folder is not in a git working tree.")
            self.logger.error("%s", refusal)
            raise refusal
        return Path(done.stdout.strip())

    def head_of(self, top: Path) -> str:
        """Return the commit the checkout is on.

        Args:
            top (Path): The checkout.

        Returns:
            str: The commit, empty when there is none.
        """
        done = self.git(top, "rev-parse", "HEAD")
        if done.returncode != 0:
            self.logger.debug("The checkout %s has no commit.", top)
            return ""
        return done.stdout.strip()

    def commit_exists(self, top: Path, commit: str) -> bool:
        """Tell whether a value names a commit of the repository.

        Args:
            top (Path): The checkout.
            commit (str): The value.

        Returns:
            bool: Whether it is a commit.
        """
        return self.git(top, "cat-file", "-e", f"{commit}^{{commit}}").returncode == 0

    def full_commit(self, top: Path, commit: str, what: str) -> str:
        """Return a full, existing commit identifier in lower case, or refuse it.

        Args:
            top (Path): The checkout.
            commit (str): The identifier.
            what (str): What it is, for the message.

        Returns:
            str: The identifier in lower case.

        Raises:
            SEVerificationError: When it is not a full identifier or names no commit.
        """
        if not self.FULL_COMMIT.match(commit):
            message = f"The {what} {commit!r} is not a full 40 character commit identifier."
            refusal = SEVerificationError(message)
            self.logger.error("%s", refusal)
            raise refusal
        if not self.commit_exists(top, commit):
            message = f"The {what} {commit} is not a commit of this repository."
            refusal = SEVerificationError(message)
            self.logger.error("%s", refusal)
            raise refusal
        return commit.lower()
