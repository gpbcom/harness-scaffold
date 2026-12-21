from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.enums import ChangeKind
from hscaffold.module.board.release.exception import SEReleaseBranchNotPushed


class ReleaseHistory:
    """Read the tags and the merged changes of a repository for a release (UC-F6-06).

    Attributes:
        KIND_PREFIXES (ClassVar[Dict[str, ChangeKind]]): The kind of a change by the prefix of its branch.
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git call may take, in seconds.
        REMOTE (ClassVar[str]): The remote the release branch is pushed to.
        NUMBER_PATTERN (ClassVar[str]): The pattern of a pull request number.
        BRANCH_PATTERN (ClassVar[str]): The pattern of a branch name in a subject.
        MERGE_SUBJECT (ClassVar[str]): The start of the subject of a pull request merge.
        RECORD_SEPARATOR (ClassVar[str]): The control character that ends a commit in the log.
        FIELD_SEPARATOR (ClassVar[str]): The control character between the fields of a commit in the log.
        ACTION (ClassVar[str]): The action an unpushed branch suggests.
        executable (str): The Git executable to run.
        root (Path): A folder of the repository.
        logger (Logger): The logger of the history.

    Notes:
        - Git runs through ``GitCommandFactory``, one list of arguments, never a shell.
        - **Only counts and identifiers are logged**, never the text of a commit message.
    """

    KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {
        "bugfix/": ChangeKind.BUGFIX,
        "feature/": ChangeKind.FEATURE,
        "hotfix/": ChangeKind.HOTFIX,
        "release/": ChangeKind.RELEASE,
    }
    GIT_TIMEOUT_S: ClassVar[int] = 120
    REMOTE: ClassVar[str] = "origin"
    NUMBER_PATTERN: ClassVar[str] = r"#([0-9]+)"
    BRANCH_PATTERN: ClassVar[str] = r"(?:feature|bugfix|hotfix|release)/[^\s()]+"
    MERGE_SUBJECT: ClassVar[str] = "Merge pull request"
    RECORD_SEPARATOR: ClassVar[str] = "\x1e"
    FIELD_SEPARATOR: ClassVar[str] = "\x1f"
    ACTION: ClassVar[str] = "Push the branch to the remote, then run the release again."

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the history reader.

        Args:
            root (Path): A folder of the repository.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.executable = "git"
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _change(self, subject: str, body: str) -> ReleaseChange:
        """Build the change of one merge commit.

        Args:
            subject (str): The subject of the commit.
            body (str): The body of the commit.

        Returns:
            ReleaseChange: The change.
        """
        found = re.search(self.NUMBER_PATTERN, subject) or re.search(self.NUMBER_PATTERN, body)
        number = int(found.group(1)) if found else None
        branch_found = re.search(self.BRANCH_PATTERN, subject)
        branch = branch_found.group(0) if branch_found else None
        kind = next(
            (value for prefix, value in self.KIND_PREFIXES.items() if branch and branch.startswith(prefix)),
            ChangeKind.OTHER,
        )
        title = subject
        if subject.startswith(self.MERGE_SUBJECT):
            title = next((line.strip() for line in body.splitlines() if line.strip()), subject)
        self.logger.debug("Read the change #%s of kind %s.", number, kind.value)
        return ReleaseChange(number=number, title=title, branch=branch, kind=kind)

    async def _run(self, arguments: List[str]) -> Tuple[int, str]:
        """Run Git once.

        Args:
            arguments (List[str]): The arguments given to Git.

        Returns:
            Tuple[int, str]: The exit code and the standard output, decoded as UTF-8.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        command = GitCommandFactory(self.executable, arguments, self.root, self.GIT_TIMEOUT_S).create()
        await command.execute()
        code = command.exit_code if command.exit_code is not None else -1
        self.logger.debug("Git %s exited with %d.", command.sub_command, code)
        return code, command.stdout.decode("utf-8", errors="replace")

    async def _read(self, arguments: List[str]) -> str:
        """Run Git and return its output, which must succeed.

        Args:
            arguments (List[str]): The arguments given to Git.

        Returns:
            str: The standard output.

        Raises:
            SEGitError: If Git exits with an error.
        """
        code, text = await self._run(arguments)
        if code != 0:
            self.logger.error("Git %s failed in %s with exit code %d.", arguments[0], self.root, code)
            raise SEGitError(f"Git {arguments[0]} failed in {self.root}.", "Check the repository, then run it again.")
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    async def tags(self) -> List[str]:
        """List the tags that match ``v*``.

        Returns:
            List[str]: The tag names.
        """
        text = await self._read(["tag", "--list", "v*"])
        found = [line.strip() for line in text.splitlines() if line.strip()]
        self.logger.debug("Found %d version tags.", len(found))
        return found

    async def head(self, branch: str) -> str:
        """Read the commit of a local branch.

        Args:
            branch (str): The branch name.

        Returns:
            str: The full commit hash.

        Raises:
            SEReleaseBranchNotPushed: If the branch does not exist.
        """
        code, text = await self._run(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}^{{commit}}"])
        if code != 0:
            self.logger.error("The branch %s does not exist in %s.", branch, self.root)
            raise SEReleaseBranchNotPushed(f"The branch {branch} does not exist.", self.ACTION)
        return text.strip()

    async def pushed(self, branch: str) -> bool:
        """Tell whether the remote holds the commit of a local branch.

        Args:
            branch (str): The branch name.

        Returns:
            bool: ``True`` only when ``origin/<branch>`` exists and points to the local commit.
        """
        local = await self.head(branch)
        code, text = await self._run(
            ["rev-parse", "--verify", "--quiet", f"refs/remotes/{self.REMOTE}/{branch}^{{commit}}"]
        )
        same = code == 0 and text.strip() == local
        self.logger.debug("The branch %s is pushed: %s.", branch, same)
        return same

    async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]:
        """Read the merge commits a branch holds that a tag does not.

        Args:
            since (Optional[str]): The tag to start after, ``None`` for the whole history.
            branch (str): The branch to read.

        Returns:
            List[ReleaseChange]: The changes, oldest first.
        """
        span = f"{since}..{branch}" if since else branch
        text = await self._read(
            [
                "log",
                "--merges",
                "--reverse",
                f"--format=%s{self.FIELD_SEPARATOR}%b{self.RECORD_SEPARATOR}",
                span,
                "--",
            ]
        )
        found: List[ReleaseChange] = []
        for record in text.split(self.RECORD_SEPARATOR):
            if not record.strip():
                continue
            subject, _, body = record.strip("\n").partition(self.FIELD_SEPARATOR)
            found.append(self._change(subject, body))
        self.logger.info("Found %d merged changes in %s.", len(found), span)
        return found
