from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.git.process.process import GitProcess


class ReviewDiff:
    """The diff of a ticket's own files that the reviewer reads (UC-F5-06).

    Attributes:
        NO_CHANGE (ClassVar[str]): The text of an empty diff.
        root (Path): The root of the repository.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the diff.

    Notes:
        - **It never stages, commits or changes the tree**: it runs ``diff`` and ``ls-files`` only.
    """

    NO_CHANGE: ClassVar[str] = "No change."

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
