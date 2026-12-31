from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.module.board.watch.diff.diff import FixDiff


class FixDiffMeasure:
    """Measure the diff of a fix round and compare it with its bounds (bound 5 of BR-F6-08).

    Attributes:
        FILES_REASON (ClassVar[str]): The reason of a diff that changes too many files.
        LINES_REASON (ClassVar[str]): The reason of a diff that changes too many lines.
        GIT_OPTIONS (ClassVar[Tuple[str, ...]]): The options given to Git before each sub-command.
        root (Path): The folder that holds the uncommitted fix.
        git (GitProcess): What runs Git, with its time limit.
        logger (Logger): The logger of the measure.

    Notes:
        - Paths are given to Git literally, so a ``*`` in a file name matches no other file.
        - A binary file counts as a changed file of no line.
    """

    FILES_REASON: ClassVar[str] = "The fix changes more files than board.watch.max-files allows."
    LINES_REASON: ClassVar[str] = "The fix changes more lines than board.watch.max-lines allows."
    GIT_OPTIONS: ClassVar[Tuple[str, ...]] = ("--literal-pathspecs",)

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the measure.

        Args:
            root (Path): The folder that holds the uncommitted fix.
            git (Optional[GitProcess]): What runs Git, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _new_lines(self, path: str) -> int:
        """Count the lines of a new file, as Git would count them once added.

        Args:
            path (str): The path of the file, from the root.

        Returns:
            int: The number of lines, 1 for a symbolic link and 0 for a binary file.
        """
        file = self.root / path
        if file.is_symlink():
            self.logger.debug("The new file %s is a symbolic link.", path)
            return 1
        data = file.read_bytes()
        if b"\0" in data:
            self.logger.debug("The new file %s is binary.", path)
            return 0
        lines = data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
        self.logger.debug("The new file %s holds %d lines.", path, lines)
        return lines

    async def _output(self, arguments: List[str]) -> List[str]:
        """Run Git in the root and split its null-terminated output.

        Args:
            arguments (List[str]): The sub-command and its arguments.

        Returns:
            List[str]: The records of the output.
        """
        output = await self.git.call([*self.GIT_OPTIONS, *arguments], self.root)
        records = [record for record in output.split("\0") if record]
        self.logger.debug("Git %s gave %d records.", arguments[0], len(records))
        return records

    async def _tracked(self, paths: Sequence[str]) -> List[Tuple[str, int]]:
        """Measure the changes of the tracked files against ``HEAD``, staged or not.

        Args:
            paths (Sequence[str]): The paths to measure.

        Returns:
            List[Tuple[str, int]]: Each changed path with the lines added plus removed.
        """
        arguments = ["diff", "HEAD", "--numstat", "-z", "--no-renames", "--relative", "--no-ext-diff", "--no-textconv"]
        changes: List[Tuple[str, int]] = []
        for record in await self._output([*arguments, "--", *paths]):
            added, removed, path = record.split("\t", 2)
            changes.append((path, sum(int(count) for count in (added, removed) if count.isdigit())))
        self.logger.debug("%d tracked files changed.", len(changes))
        return changes

    async def _untracked(self, paths: Sequence[str]) -> List[Tuple[str, int]]:
        """Measure the new files that Git does not track and does not ignore.

        Args:
            paths (Sequence[str]): The paths to measure.

        Returns:
            List[Tuple[str, int]]: Each new path with its number of lines.
        """
        found = await self._output(["ls-files", "--others", "--exclude-standard", "-z", "--", *paths])
        changes = [(path, self._new_lines(path)) for path in found]
        self.logger.debug("%d files are new.", len(changes))
        return changes

    ############################
    # Publicly Exposed Methods #
    ############################

    def past(self, diff: FixDiff, settings: BoardWatchConfig) -> Optional[str]:
        """Tell which bound a diff is past.

        Args:
            diff (FixDiff): The size of the diff.
            settings (BoardWatchConfig): The bounds.

        Returns:
            Optional[str]: ``FILES_REASON``, else ``LINES_REASON``, else ``None`` within both bounds.
        """
        reason: Optional[str] = None
        if diff.file_count > settings.max_files:
            reason = self.FILES_REASON
        elif diff.lines > settings.max_lines:
            reason = self.LINES_REASON
        self.logger.debug(
            "A diff of %d files and %d lines is past a bound: %s.", diff.file_count, diff.lines, reason is not None
        )
        return reason

    async def measure(self, paths: Sequence[str]) -> FixDiff:
        """Measure the uncommitted changes of some paths against ``HEAD``.

        Args:
            paths (Sequence[str]): The paths to measure, from the root.

        Returns:
            FixDiff: The files changed and the lines added plus removed, empty for no path.

        Notes:
            - An error of Git is not caught.
        """
        if not paths:
            self.logger.debug("No path to measure.")
            return FixDiff()
        changes = await self._tracked(paths) + await self._untracked(paths)
        diff = FixDiff(files=[path for path, _ in changes], lines=sum(lines for _, lines in changes))
        self.logger.info("Measured a diff of %d files and %d lines.", diff.file_count, diff.lines)
        return diff
