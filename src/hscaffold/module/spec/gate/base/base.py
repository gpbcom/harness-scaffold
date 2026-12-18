from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.spec.exception import SESpecBaseUnreadable


class SpecGateBase:
    """Read the Git base of the gate: its commit, the files changed since it and their text there.

    Attributes:
        OPTION_START (ClassVar[str]): The start of a reference that Git would read as an option.
        SEPARATOR (ClassVar[str]): The separator of the names Git lists with ``-z``.
        ACTION (ClassVar[str]): What to do when the base cannot be read.
        root (Path): The project root, where Git runs.
        git (GitProcess): The only way Git is called.
        logger (Logger): Logger instance.

    Notes:
        - Nothing is written and Git never prompts.
        - Every failure to read the base raises, so the gate never passes by default.
    """

    OPTION_START: ClassVar[str] = "-"
    SEPARATOR: ClassVar[str] = "\0"
    ACTION: ClassVar[str] = "Fetch the base, or name another one with --base."

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.git = git if git else GitProcess()

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, what: str, why: str) -> SESpecBaseUnreadable:
        """Build the exception of a base that cannot be read.

        Args:
            what (str): The base or the commit, which the message names.
            why (str): The reason.

        Returns:
            SESpecBaseUnreadable: The exception, to raise.
        """
        self.logger.debug("Building the refusal of %s.", what)
        return SESpecBaseUnreadable(f"Cannot read the base {what}: {why}", self.ACTION)

    def _names(self, output: bytes) -> List[str]:
        """Split the names Git lists with ``-z``.

        Args:
            output (bytes): The raw output.

        Returns:
            List[str]: The names, with ``/`` separators.
        """
        text = output.decode("utf-8", errors="surrogateescape")
        self.logger.debug("Listing %d characters of names.", len(text))
        return [name for name in text.split(self.SEPARATOR) if name]

    async def _lines(self, arguments: List[str], commit: str) -> List[str]:
        """Run Git and list the names it prints.

        Args:
            arguments (List[str]): The arguments given to Git.
            commit (str): The commit, which an error names.

        Returns:
            List[str]: The names.

        Raises:
            SESpecBaseUnreadable: When Git fails.
        """
        try:
            return self._names(await self.git.call_bytes(arguments, self.root))
        except SEGitError as error:
            self.logger.error("The base %s cannot be read.", commit)
            raise self._unreadable(commit, str(error)) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    async def resolve(self, reference: str) -> str:
        """Find the commit where HEAD left a reference.

        Args:
            reference (str): The branch, tag or commit of the base.

        Returns:
            str: The merge base of the reference and HEAD.

        Raises:
            SESpecBaseUnreadable: When the reference starts with ``-``, is unknown, or Git fails.
        """
        if reference.startswith(self.OPTION_START):
            self.logger.error("The base %s cannot be read.", reference)
            raise self._unreadable(reference, "a reference cannot start with a dash.")
        try:
            await self.git.call(["rev-parse", "--verify", f"{reference}^{{commit}}"], self.root)
            commit = (await self.git.call(["merge-base", reference, "HEAD"], self.root)).strip()
        except SEGitError as error:
            self.logger.error("The base %s cannot be read.", reference)
            raise self._unreadable(reference, str(error)) from error
        self.logger.info("The base %s left HEAD at %s.", reference, commit)
        return commit

    async def changed(self, commit: str) -> List[str]:
        """List the files changed since a commit.

        Args:
            commit (str): The commit of the base.

        Returns:
            List[str]: The files committed, staged, unstaged or untracked, relative to the root, sorted, with no
                deleted file and a moved file under its new name.

        Raises:
            SESpecBaseUnreadable: When Git fails.
        """
        tracked = await self._lines(
            ["diff", "--name-only", "--no-renames", "--diff-filter=d", "--relative", "-z", commit], commit
        )
        untracked = await self._lines(["ls-files", "--others", "--exclude-standard", "-z"], commit)
        files = sorted(set(tracked) | set(untracked))
        self.logger.info("%d files changed since %s.", len(files), commit)
        return files

    async def text(self, commit: str, file: str) -> Optional[str]:
        """Read a file as it was at a commit.

        Args:
            commit (str): The commit of the base.
            file (str): The file, relative to the root.

        Returns:
            Optional[str]: The text, ``None`` when the file is not there or is not UTF-8.

        Raises:
            SESpecBaseUnreadable: When Git fails or the commit is unknown.
        """
        try:
            code, _ = await self.git.probe(["cat-file", "-e", f"{commit}^{{commit}}"], self.root)
            if code != 0:
                self.logger.error("The base %s cannot be read.", commit)
                raise self._unreadable(commit, "the commit is unknown.")
            code, _ = await self.git.probe(["cat-file", "-e", f"{commit}:./{file}"], self.root)
            if code != 0:
                self.logger.debug("%s is not at %s.", file, commit)
                return None
            raw = await self.git.call_bytes(["show", f"{commit}:./{file}"], self.root)
        except SEGitError as error:
            self.logger.error("The base %s cannot be read.", commit)
            raise self._unreadable(commit, str(error)) from error
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            self.logger.warning("%s is not UTF-8 at %s.", file, commit)
            return None
