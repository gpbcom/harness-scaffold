from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.github.staged.models.staged_tidy import StagedTidy
from bootstrap_harness.layout.derived_files import DerivedFiles


class StagedTidier:
    """The pre-commit step that formats the staged Python files (TKT-13).

    Attributes:
        FORMAT_COMMAND (str): The command that formats a file by hand.
        derived (DerivedFiles): Formats the Python files.
        logger (Logger): Logger instance.

    Notes:
        - **Formatting is right before every commit**, so that neither CI nor the verifier nor the reviewer spends a
          round on it.
        - A ticket's commit is built by ``ticket_tree.py finish`` with ``git commit-tree``, which runs no git hook:
          ``DerivedFiles.refresh`` does the same work in its clean tree. This step covers every commit made with
          ``git commit``, run by ``.githooks/pre-commit`` once the GitFlow rules let the commit through.
        - **It never stages work the person left unstaged.** A staged Python file that also has unstaged changes is
          judged on its staged content: when ruff would reformat it, the commit is refused with the way out. Every
          other staged Python file is formatted and staged again.
        - **It draws no README graph** (TKT-29, L-144): the graphs are drawn when the phase ends, for the whole
          repository, so a commit leaves them as they are.
        - A missing ``ruff`` is a note and lets the commit through: CI checks the format anyway.
    """

    FORMAT_COMMAND: ClassVar[str] = "uv run ruff format"

    def __init__(self, derived: Optional[DerivedFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            derived (Optional[DerivedFiles]): The formatter. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.derived = derived if derived else DerivedFiles(logger=self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, root: Path, *args: str) -> str:
        """Run git in a work tree and return its output.

        Args:
            root (Path): The top of the work tree.
            *args (str): The git arguments.

        Returns:
            str: What git printed on stdout.
        """
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout

    def _names(self, root: Path, *args: str) -> List[str]:
        """Return the paths a git command lists with ``-z``.

        Args:
            root (Path): The top of the work tree.
            *args (str): The git arguments, ``-z`` included.

        Returns:
            List[str]: The paths, relative to the top.
        """
        return [name for name in self._git(root, *args).split("\0") if name]

    def _staged_content(self, root: Path, name: str) -> bytes:
        """Return the staged content of a file.

        Args:
            root (Path): The top of the work tree.
            name (str): The file, relative to the top.

        Returns:
            bytes: Its content in the index.
        """
        return subprocess.run(["git", "show", f":{name}"], cwd=root, capture_output=True, check=True).stdout

    def _tidy_python(self, root: Path, staged: List[str], dirty: Set[str]) -> Tuple[List[str], List[str], List[str]]:
        """Format the staged Python files that have no unstaged change, and judge the others.

        Args:
            root (Path): The top of the work tree.
            staged (List[str]): The staged files.
            dirty (Set[str]): The files with unstaged changes and the untracked ones.

        Returns:
            Tuple[List[str], List[str], List[str]]: The files formatted and staged again, the refusals and the notes.
        """
        formatter = self.derived.formatter
        python = formatter.formatted_files(root, staged)
        if not python:
            self.logger.debug("No staged Python file.")
            return [], [], []
        if formatter.tool(root) is None:
            self.logger.warning("%d staged Python files are not formatted: ruff is missing.", len(python))
            return [], [], ["the staged Python files are not formatted: ruff is not installed."]
        refusals: List[str] = []
        notes: List[str] = []
        for name in (name for name in python if name in dirty):
            verdict = formatter.needs_format(root, name, self._staged_content(root, name))
            if verdict is None:
                notes.append(f"{name} is not judged: ruff failed on its staged content.")
            elif verdict:
                refusals.append(
                    f"{name} is not formatted as staged and has unstaged changes: stage the whole file, "
                    f"or run {self.FORMAT_COMMAND} {name} and stage it."
                )
        formatted, left = formatter.format_files(root, [name for name in python if name not in dirty])
        if formatted:
            self._git(root, "add", "--", *formatted)
        self.logger.info("Formatted and staged %d files, refused %d.", len(formatted), len(refusals))
        return formatted, refusals, notes + left

    ############################
    # Publicly Exposed Methods #
    ############################

    def top(self, folder: Path) -> Path:
        """Return the top of the work tree a folder sits in.

        Args:
            folder (Path): The folder, such as the current one.

        Returns:
            Path: The top of its work tree.

        Raises:
            subprocess.CalledProcessError: When the folder is in no git work tree.
        """
        return Path(self._git(folder, "rev-parse", "--show-toplevel").strip())

    def tidy(self, root: Path) -> StagedTidy:
        """Format the staged Python files, then stage them.

        Args:
            root (Path): The top of the work tree.

        Returns:
            StagedTidy: What was formatted, what is refused and the notes.
        """
        staged = self._names(root, "diff", "--cached", "--name-only", "-z", "--no-renames")
        if not staged:
            self.logger.debug("Nothing is staged.")
            return StagedTidy([], [], [])
        dirty = set(self._names(root, "diff", "--name-only", "-z"))
        dirty |= set(self._names(root, "ls-files", "--others", "--exclude-standard", "-z"))
        formatted, refusals, notes = self._tidy_python(root, staged, dirty)
        if refusals:
            self.logger.info("Refused %d staged Python files.", len(refusals))
        return StagedTidy(formatted, refusals, notes)
