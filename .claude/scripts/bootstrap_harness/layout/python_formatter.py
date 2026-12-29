from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources


class PythonFormatter:
    """Formats Python files with the repository's locked ruff, as CI's ``ruff format --check`` wants them (TKT-13).

    Attributes:
        TOOL (str): The formatter.
        VENV_TOOL (str): Where the locked formatter sits in a tree, once ``uv sync`` installed it.
        SUFFIX (str): The extension of the Python files.
        SUFFIXES (Tuple[str, ...]): The extensions of the files it formats: Python, and Markdown, whose Python blocks
            ruff formats.
        FORMAT_TIMEOUT_S (int): How long one run of the formatter may take.
        CHECK_EXIT (int): The exit code of ``ruff format --check`` for content it would reformat.
        repository (Path): The repository whose locked formatter is used when the tree has none.
        logger (Logger): Logger instance.

    Notes:
        - **The formatter is the locked one**: ``<tree>/.venv/bin/ruff``, else that of ``repository`` (the
          harness's own checkout, since a clean tree has no ``.venv``), else the first ``ruff`` on the ``PATH``.
        - It runs in the tree, with ``--force-exclude``, so that the tree's ``pyproject.toml`` sets the line length
          and the excluded files, exactly as CI runs it, and with ``--no-cache``, so that it leaves no ``.ruff_cache``
          in the tree (TKT-27).
        - A missing ruff or a failed run is a note, never a failure: CI's ``ruff format --check`` still refuses an
          unformatted file.
        - **Markdown pages are formatted too**: CI's ``ruff format --check .`` formats their Python blocks, so a page
          left as written failed CI after its ticket's checks passed (L-200).
    """

    TOOL: ClassVar[str] = "ruff"
    VENV_TOOL: ClassVar[str] = ".venv/bin/ruff"
    SUFFIX: ClassVar[str] = ".py"
    SUFFIXES: ClassVar[Tuple[str, ...]] = (".py", ".md")
    FORMAT_TIMEOUT_S: ClassVar[int] = 300
    CHECK_EXIT: ClassVar[int] = 1

    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the formatter.

        Args:
            repository (Optional[Path]): The repository whose locked formatter is the fallback. Defaults to the one
                that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else ReadmeSources.ROOT
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _contents(self, tree: Path, names: List[str]) -> Dict[str, bytes]:
        """Return the bytes of some files of a tree.

        Args:
            tree (Path): The tree.
            names (List[str]): The files, relative to the tree.

        Returns:
            Dict[str, bytes]: The content of each file, by name.
        """
        return {name: (tree / name).read_bytes() for name in names}

    ############################
    # Publicly Exposed Methods #
    ############################

    def python_files(self, tree: Path, names: Iterable[str]) -> List[str]:
        """Return the Python files among some names that exist in a tree.

        Args:
            tree (Path): The tree.
            names (Iterable[str]): Files, relative to the tree.

        Returns:
            List[str]: The ``.py`` files that are regular files of the tree, sorted and without duplicates.
        """
        return sorted({name for name in names if name.endswith(self.SUFFIX) and (tree / name).is_file()})

    def formatted_files(self, tree: Path, names: Iterable[str]) -> List[str]:
        """Return the files ruff formats among some names that exist in a tree: Python files and Markdown pages.

        Args:
            tree (Path): The tree.
            names (Iterable[str]): Files, relative to the tree.

        Returns:
            List[str]: The ``.py`` and ``.md`` files that are regular files of the tree, sorted and without duplicates.
        """
        return sorted({name for name in names if name.endswith(self.SUFFIXES) and (tree / name).is_file()})

    def tool(self, tree: Path) -> Optional[str]:
        """Return the ruff to run in a tree.

        Args:
            tree (Path): The tree.

        Returns:
            Optional[str]: The tree's locked ruff, the repository's, the one on the ``PATH``, or ``None``.
        """
        self.logger.debug("Looking for the ruff of %s.", tree)
        for candidate in (tree / self.VENV_TOOL, self.repository / self.VENV_TOOL):
            if candidate.is_file():
                return str(candidate)
        return shutil.which(self.TOOL)

    def format_files(self, tree: Path, names: Iterable[str]) -> Tuple[List[str], List[str]]:
        """Format the Python files and the Markdown pages among some names, in a tree.

        Args:
            tree (Path): The tree.
            names (Iterable[str]): Files, relative to the tree: only the ``.py`` and ``.md`` ones that exist are
                formatted.

        Returns:
            Tuple[List[str], List[str]]: The files whose bytes changed, and a note when ruff is missing or failed.
        """
        files = self.formatted_files(tree, names)
        if not files:
            self.logger.debug("No Python file to format in %s.", tree)
            return [], []
        tool = self.tool(tree)
        if tool is None:
            self.logger.warning("%d Python files are not formatted: %s is missing.", len(files), self.TOOL)
            return [], [f"the Python files are not formatted: {self.TOOL} is not installed."]
        before = self._contents(tree, files)
        command = [tool, "format", "--no-cache", "--force-exclude", "--", *files]
        try:
            result = subprocess.run(
                command, cwd=tree, capture_output=True, text=True, timeout=self.FORMAT_TIMEOUT_S, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            self.logger.warning("%s format did not run (%s).", self.TOOL, type(error).__name__)
            return [], [f"the Python files are not formatted: {self.TOOL} format failed ({type(error).__name__})."]
        notes: List[str] = []
        if result.returncode != 0:
            self.logger.warning("%s format exited with %d.", self.TOOL, result.returncode)
            notes.append(f"some Python files are not formatted: {self.TOOL} format exited with {result.returncode}.")
        changed = [name for name in files if (tree / name).read_bytes() != before[name]]
        self.logger.info("Formatted %d of %d Python files.", len(changed), len(files))
        return changed, notes

    def needs_format(self, tree: Path, name: str, content: bytes) -> Optional[bool]:
        """Tell whether ruff would reformat some content of a Python file.

        Args:
            tree (Path): The tree whose settings apply.
            name (str): The file the content is of, relative to the tree.
            content (bytes): The content to judge, such as the staged one.

        Returns:
            Optional[bool]: True when ruff would reformat it, False when it is formatted or excluded, ``None`` when
            ruff is missing or failed.
        """
        tool = self.tool(tree)
        if tool is None:
            self.logger.debug("%s cannot be judged: %s is missing.", name, self.TOOL)
            return None
        command = [tool, "format", "--check", "--no-cache", "--force-exclude", "--stdin-filename", name, "-"]
        try:
            result = subprocess.run(
                command, cwd=tree, input=content, capture_output=True, timeout=self.FORMAT_TIMEOUT_S, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            self.logger.warning("%s was not judged (%s).", name, type(error).__name__)
            return None
        if result.returncode not in (0, self.CHECK_EXIT):
            self.logger.warning("%s format --check exited with %d on %s.", self.TOOL, result.returncode, name)
            return None
        return result.returncode == self.CHECK_EXIT
