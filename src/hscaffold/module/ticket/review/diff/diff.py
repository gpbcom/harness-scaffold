from __future__ import annotations

# Standard library imports
import hashlib
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.git.process.process import GitProcess


class ReviewDiff:
    """The diff of a ticket's own files that the reviewer reads (UC-F5-06).

    Attributes:
        NO_CHANGE (ClassVar[str]): The text of an empty diff.
        INDEX_FOLDER (ClassVar[str]): The folder of the Git directory that holds the temporary indexes.
        INDEX_PREFIX (ClassVar[str]): The prefix of the name of a temporary index.
        root (Path): The root of the repository.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the diff.

    Notes:
        - **It never changes the real index, the working tree, ``HEAD`` or the refs, and commits nothing.**
        - A snapshot stages the own files in a temporary index below the Git directory, removed whatever happens. It
          writes only the blob and tree objects of the snapshot.
    """

    NO_CHANGE: ClassVar[str] = "No change."
    INDEX_FOLDER: ClassVar[str] = "hscaffold"
    INDEX_PREFIX: ClassVar[str] = ".review-index."

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the diff reader.

        Args:
            root (Path): The root of the repository.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _added(self, relative: str) -> str:
        """Write a new file in full, as an added file of a diff.

        Args:
            relative (str): The path of the file, relative to the root.

        Returns:
            str: The diff of the added file, empty when it cannot be read as text.
        """
        try:
            content = (self.root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("Skipping %s: %s.", relative, type(error).__name__)
            return ""
        lines = content.splitlines()
        head = [f"diff --git a/{relative} b/{relative}", "new file mode 100644", "--- /dev/null", f"+++ b/{relative}"]
        if lines:
            head.append(f"@@ -0,0 +1,{len(lines)} @@")
            head.extend("+" + line for line in lines)
        return "\n".join(head) + "\n"

    async def _stageable(self, own_files: Sequence[str], environment: Dict[str, str]) -> List[str]:
        """Keep the own paths that ``git add`` can match.

        Args:
            own_files (Sequence[str]): The own files, a path ending in ``/`` being a folder.
            environment (Dict[str, str]): The environment that points Git at the temporary index.

        Returns:
            List[str]: The paths that are tracked, or that hold a new file Git does not ignore.
        """
        stageable: List[str] = []
        for path in own_files:
            arguments = ["ls-files", "--cached", "--others", "--exclude-standard", "--", path]
            if await self.git.call(arguments, self.root, environment):
                stageable.append(path)
        self.logger.debug("Kept %d of %d own paths for the snapshot.", len(stageable), len(own_files))
        return stageable

    ############################
    # Publicly Exposed Methods #
    ############################

    def fingerprint(self, text: str) -> str:
        """Hash a diff.

        Args:
            text (str): The text of the diff.

        Returns:
            str: The hexadecimal SHA-256 of the text.
        """
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    async def text(self, own_files: Sequence[str]) -> str:
        """Give the diff against ``HEAD`` of the own files.

        Args:
            own_files (Sequence[str]): The own files, a path ending in ``/`` being a folder.

        Returns:
            str: The tracked changes, then each new untracked file in full, or ``NO_CHANGE`` when there is none.
        """
        if not own_files:
            self.logger.debug("No own file, so no change.")
            return self.NO_CHANGE
        paths = ["--", *own_files]
        tracked = await self.git.call(["diff", "HEAD", *paths], self.root)
        listing = await self.git.call(["ls-files", "--others", "--exclude-standard", *paths], self.root)
        parts: List[str] = [tracked] if tracked.strip() else []
        parts.extend(added for added in (self._added(name) for name in listing.splitlines() if name) if added)
        self.logger.debug("Read the diff of %d own paths in %d parts.", len(own_files), len(parts))
        return "".join(parts) if parts else self.NO_CHANGE

    async def snapshot(self, own_files: Sequence[str]) -> str:
        """Write the tree of ``HEAD`` with the own files as they are now in the working tree.

        Args:
            own_files (Sequence[str]): The own files, a path ending in ``/`` being a folder.

        Returns:
            str: The hexadecimal ID of the Git tree, the same for the same content.

        Raises:
            SEGitError: If Git fails.
        """
        git_dir = await self.git.call(["rev-parse", "--absolute-git-dir"], self.root)
        folder = Path(git_dir.rstrip("\n")) / self.INDEX_FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(prefix=self.INDEX_PREFIX, dir=folder)
        os.close(descriptor)
        environment = {"GIT_INDEX_FILE": name}
        try:
            code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", "HEAD"], self.root)
            await self.git.call(["read-tree", "HEAD" if code == 0 else "--empty"], self.root, environment)
            paths = await self._stageable(own_files, environment)
            if paths:
                await self.git.call(["add", "-A", "--", *paths], self.root, environment)
            tree = (await self.git.call(["write-tree"], self.root, environment)).strip()
        finally:
            Path(name).unlink(missing_ok=True)
            Path(f"{name}.lock").unlink(missing_ok=True)
        self.logger.debug("Took a snapshot of %d own paths.", len(own_files))
        return tree

    async def since(self, tree: str, own_files: Sequence[str]) -> str:
        """Give the diff of the own files from a tree to what they are now.

        Args:
            tree (str): The ID of the tree to compare with, as ``snapshot`` gave it.
            own_files (Sequence[str]): The own files, a path ending in ``/`` being a folder.

        Returns:
            str: The diff, ``NO_CHANGE`` when it is empty, or the diff of ``text`` when Git does not know the tree.

        Raises:
            SEGitError: If Git fails.
        """
        if not own_files:
            self.logger.debug("No own file, so no change since the tree.")
            return self.NO_CHANGE
        code, _ = await self.git.probe(["cat-file", "-e", f"{tree}^{{tree}}"], self.root)
        if code != 0:
            self.logger.warning("Git does not know the tree to compare with, so the whole diff is read.")
            return await self.text(own_files)
        current = await self.snapshot(own_files)
        text = await self.git.call(["diff", tree, current, "--", *own_files], self.root)
        self.logger.debug("Read the diff since a tree of %d own paths.", len(own_files))
        return text if text else self.NO_CHANGE
