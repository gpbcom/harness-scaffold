from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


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
        git (TicketGit): Runs git, to find a path in ``HEAD``.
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
        - **A path that names no file or folder of the repository is no guard, in ``tests/convention/`` too** (T3.28,
          2026-12-18): K14 named ``tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt``, a path the
          Python pack's skeleton writes into a user's project, as its blocker, and the run stopped on it as a guard
          test, while the failing test was the ticket's own ``test_unchanged.py`` of K07. A path is the repository's
          when it is in the ticket's home or in ``HEAD``, a deleted one included.
        - Any other path of ``tests/`` that is not a file of the home is no guard either: it walks nothing yet.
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

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the guards.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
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

    def _in_repository(self, top: Path, name: str) -> bool:
        """Tell whether a path names a file or a folder of the repository: in the ticket's home or in ``HEAD``.

        Args:
            top (Path): The ticket's home.
            name (str): The path, relative to the repository.

        Returns:
            bool: True when the path is in the home, or in ``HEAD`` (a file the home deleted).
        """
        found = (top / name).exists() or not self.git.command(top, "cat-file", "-e", f"HEAD:{name}", check=False)[0]
        self.logger.debug("%s is in the repository: %s.", name, found)
        return found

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
            if not self._in_repository(top, path):
                self.logger.info("%s names no file or folder of the repository: no guard (TKT-19).", path)
                return ""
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
