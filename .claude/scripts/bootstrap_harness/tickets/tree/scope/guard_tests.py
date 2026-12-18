from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Optional, Pattern, Tuple


class GuardTests:
    """The tests that guard code no task of a ticket owns: never given to a fixer, nor changed by one (TKT-19).

    Attributes:
        CONVENTIONS (str): The folder of the convention tests, its scanners and its fixtures: every file is a guard.
        TESTS (str): The folder of the repository's tests.
        HARNESS_TESTS (Tuple[str, ...]): The folders of the harness's own tests, which guard no engine code.
        SOURCE_ROOT (Pattern[str]): The root of the engine's source tree itself, never a folder below it:
            ``ROOT / "src" / "hscaffold"`` or ``"src/hscaffold"``.
        WALK (Pattern[str]): A walk of a folder: ``rglob``, ``os.walk`` or ``Path.walk``.
        FILE_ROOT (str): What a test that reads the repository's own files starts its paths from.
        CONVENTION_KIND (str): What a file of ``tests/convention/`` is, in a reason.
        SOURCE_KIND (str): What a test that walks the source tree is, in a reason.
        logger (Logger): Logger instance.

    Notes:
        - **A guard test fails on the ticket's code, never on itself** (T3.24, 2026-12-18): the fixer K06 was blocked by
          ``tests/extension/pack/test_language_name.py``, which scans all of ``src/hscaffold/`` for language names,
          ``adopt`` gave it the file, and K06 exempted its own ``enums.py`` from the test. The fix is a design change
          of the ticket's own code, or a plan change the person approves (TKT-11).
        - A guard is recognised by a rule, not a list, so that a new one is covered unchanged: every file of
          ``tests/convention/``, and every Python file of ``tests/`` (the harness's own tests left out) whose code walks
          the repository's whole source tree: a path from ``__file__`` to ``src/hscaffold`` itself, never only to a
          folder below it (a pack's own test), and a walk of a folder. A test that builds a project in a temporary
          folder names no path from ``__file__``.
        - A file that does not exist yet is no guard, but in ``tests/convention/``.
    """

    CONVENTIONS: ClassVar[str] = "tests/convention"
    TESTS: ClassVar[str] = "tests"
    HARNESS_TESTS: ClassVar[Tuple[str, ...]] = ("tests/harness", "tests/ci")
    SOURCE_ROOT: ClassVar[Pattern[str]] = re.compile(
        r"""["']src["']\s*/\s*["']hscaffold["'](?!\s*/)|["']src/hscaffold/?["']"""
    )
    WALK: ClassVar[Pattern[str]] = re.compile(r"\.rglob\(|\bos\.walk\(|\.walk\(\s*\)")
    FILE_ROOT: ClassVar[str] = "__file__"
    CONVENTION_KIND: ClassVar[str] = "a convention test"
    SOURCE_KIND: ClassVar[str] = "a guard test that walks the whole source tree"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guards.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _under(self, name: str, folder: str) -> bool:
        """Tell whether a path is a folder or lies below it.

        Args:
            name (str): A path relative to the repository.
            folder (str): A folder relative to the repository.

        Returns:
            bool: True when ``name`` is ``folder`` or below it.
        """
        return name == folder or name.startswith(folder + "/")

    def _walks_the_source(self, path: Path) -> bool:
        """Tell whether a Python file walks the repository's source tree.

        Args:
            path (Path): The file.

        Returns:
            bool: True when it reads paths from its own location, names the source tree and walks a folder.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.debug("%s cannot be read (%s): no guard.", path, type(error).__name__)
            return False
        return self.FILE_ROOT in text and bool(self.SOURCE_ROOT.search(text)) and bool(self.WALK.search(text))

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind(self, top: Path, name: str) -> str:
        """Return what kind of guard test a file is, or ``""`` when it is none.

        Args:
            top (Path): The ticket's home, where the file is read.
            name (str): The file, relative to the repository.

        Returns:
            str: ``CONVENTION_KIND``, ``SOURCE_KIND`` or ``""``.
        """
        path = name.strip().removeprefix("./")
        if self._under(path, self.CONVENTIONS):
            self.logger.debug("%s is a convention test.", path)
            return self.CONVENTION_KIND
        if (
            not self._under(path, self.TESTS)
            or any(self._under(path, folder) for folder in self.HARNESS_TESTS)
            or PurePosixPath(path).suffix != ".py"
            or not (top / path).is_file()
        ):
            return ""
        found = self.SOURCE_KIND if self._walks_the_source(top / path) else ""
        self.logger.debug("%s: %s.", path, found or "no guard")
        return found
