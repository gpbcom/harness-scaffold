from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.kinds.code_check import CodeCheck
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.ticket_checks import TicketChecks


class PythonChecks(CodeCheck):
    """The checks of the Python files a ticket changed: ruff, mypy and pytest, as ``AGENT.md`` and CI run them.

    Attributes:
        PROJECT_PREFIXES (Tuple[str, ...]): The folders of Python code that ruff checks.
        ENGINE_PREFIXES (Tuple[str, ...]): The folders of Python code that CI's engine job checks and tests.
        HARNESS_PREFIXES (Tuple[str, ...]): The folders of the harness and CI Python, which CI's harness job checks and
            tests.
        WORKSPACE_FILES (Tuple[str, ...]): The files every job of CI depends on.
        MARKDOWN_SUFFIX (str): The extension of the Markdown files, whose Python blocks ruff formats too.
        ENGINE_MYPY (Tuple[str, ...]): The mypy arguments of CI's engine job.
        ENGINE_IGNORES (Tuple[str, ...]): What CI's engine job leaves out of pytest: the harness's own tests.
        CI_ENVIRONMENT (Dict[str, str]): The variables GitHub Actions sets on every job, given to each pytest.
        packages (PythonPackages): The Python packages, their test folders and the pytest command.
        logger (Logger): Logger instance.

    Notes:
        - A change under ``src/``, ``packaging/`` or ``tests/`` (the harness's tests aside) gets what CI's engine job
          runs: ruff, ``mypy src tests`` and ``pytest tests`` without ``tests/harness`` and ``tests/ci``.
        - **``packaging/`` is the engine job's too**: CI runs ``ruff check .`` and ``ruff format --check .`` on every
          file, and ``mypy src tests`` follows the imports of ``tests/packaging/`` into it. Left out of the prefixes,
          a ticket that changed only ``packaging/`` passed its checks, and its pull request failed CI's lint.
        - A change under ``.claude/``, ``.github/``, ``tests/harness`` or ``tests/ci`` gets what CI's harness job runs:
          ruff and ``pytest tests/harness tests/ci``, with ``tests/convention``, which judges that code too. The
          harness job runs no mypy.
        - A change to ``pyproject.toml`` or ``uv.lock`` reaches every job, so it gets both.
        - **Every pytest runs with ``CI_ENVIRONMENT``, as on GitHub's runners**: Typer and Rich force a terminal's
          styles under ``GITHUB_ACTIONS``, so a test of piped output passed here and failed in CI, and the ticket's pull
          request went red after its checks passed (T0.09, L-67).
        - **A changed Markdown file gets ``ruff format --check`` too, wherever it is**: ruff formats the Python blocks
          of Markdown pages, and CI runs ``ruff format --check .``. Left out, T9.31's interface page passed its checks
          with a signature past 120 characters, and its pull request failed CI's format step (L-200).
    """

    PROJECT_PREFIXES: ClassVar[Tuple[str, ...]] = ("src/", "packaging/", "tests/", ".claude/", ".github/")
    ENGINE_PREFIXES: ClassVar[Tuple[str, ...]] = ("src/", "packaging/", "tests/")
    HARNESS_PREFIXES: ClassVar[Tuple[str, ...]] = (".claude/", ".github/", "tests/harness/", "tests/ci/")
    WORKSPACE_FILES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "uv.lock")
    MARKDOWN_SUFFIX: ClassVar[str] = ".md"
    ENGINE_MYPY: ClassVar[Tuple[str, ...]] = ("src", "tests", "--exclude", "^tests/(harness|ci)/")
    ENGINE_IGNORES: ClassVar[Tuple[str, ...]] = ("--ignore=tests/harness", "--ignore=tests/ci")
    CI_ENVIRONMENT: ClassVar[Dict[str, str]] = {"CI": "true", "GITHUB_ACTIONS": "true"}

    def __init__(self, packages: Optional[PythonPackages] = None, logger: Optional[Logger] = None) -> None:
        """Create the Python checks.

        Args:
            packages (Optional[PythonPackages]): The Python packages. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.packages = packages if packages else PythonPackages()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Run ruff, mypy and pytest on the Python files the ticket changed, and ruff format on its Markdown pages.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed.
        """
        root = checks.root
        files = [
            f for f in changed if f.endswith(".py") and f.startswith(self.PROJECT_PREFIXES) and (root / f).exists()
        ]
        pages = [f for f in changed if f.endswith(self.MARKDOWN_SUFFIX) and (root / f).exists()]
        workspace = any(f in self.WORKSPACE_FILES for f in changed)
        if files or pages:
            formatted = [*files, *pages]
            checks.check(
                "ruff format", ["uv", "run", "ruff", "format", "--check", "--force-exclude", *formatted], formatted[0]
            )
        if not files and not workspace:
            checks.skip("python", "no Python project file changed")
            return
        if files:
            checks.check("ruff check", ["uv", "run", "ruff", "check", *files], files[0])
        harness = workspace or any(f.startswith(self.HARNESS_PREFIXES) for f in files)
        engine = workspace or any(
            f.startswith(self.ENGINE_PREFIXES) and not f.startswith(self.HARNESS_PREFIXES) for f in files
        )
        if engine:
            if self.packages.source_folders(root):
                checks.check("mypy", ["uv", "run", "mypy", *self.ENGINE_MYPY], "src")
            else:
                checks.skip("mypy", "not run, no source folder of a Python package in the tree")
            tests = self.packages.ENGINE_TESTS
            if (root / tests).is_dir():
                checks.check(
                    "pytest",
                    self.packages.pytest_command(tests, root, self.ENGINE_IGNORES),
                    tests,
                    env=self.CI_ENVIRONMENT,
                )
            else:
                checks.skip("pytest", "no test folder in the tree")
        if harness:
            folders = [f for f in self.packages.HARNESS_TESTS if (root / f).is_dir()]
            if folders:
                checks.check(
                    "pytest harness",
                    self.packages.pytest_command(folders[0], root, tuple(folders[1:])),
                    folders[0],
                    env=self.CI_ENVIRONMENT,
                )
            conventions = self.packages.CONVENTIONS
            if not engine and (root / conventions).is_dir():
                checks.check(
                    "pytest conventions",
                    self.packages.pytest_command(conventions, root),
                    conventions,
                    env=self.CI_ENVIRONMENT,
                )
        self.logger.debug("Checked %d Python files.", len(files))

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Run ruff, mypy and pytest on the Python files the ticket changed, as CI's jobs do.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed.

        Notes:
            pytest's folder of this run (``run_pytest_temp``) is removed when the checks end, whatever their outcome.
        """
        try:
            self._apply(checks, changed)
        finally:
            self.packages.trees.remove_run_pytest_temp(checks.root)
