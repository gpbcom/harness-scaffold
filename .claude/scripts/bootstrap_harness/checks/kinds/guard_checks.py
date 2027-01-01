from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.kinds.python_checks import PythonChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.models.json_types import JsonTypes


class GuardChecks:
    """The guard tests a blocked task named, judged again in the tree of the ticket's own changes (TKT-19, TKT-6).

    Attributes:
        TEST_FILE (re.Pattern[str]): A test file's path: its name is ``test_*.py``.
        ABSENT_REASON (str): Why a guard absent from the ticket's own tree outside ``tests/convention/`` passes.
        NO_TEST_REASON (str): Why a guard that is neither a test file nor under ``tests/convention/`` is not judged.
        runner (CheckCommands): Runs pytest.
        packages (PythonPackages): The convention tests' folder and the pytest command.
        logger (Logger): Logger instance.

    Notes:
        - Several tickets share the main checkout (TKT-16), each one's work uncommitted, and a ticket writes its tests
          first (TKT-4): a convention test, or a test of another ticket that imports code not written yet, fails there
          on that other ticket's unfinished work. The ticket is done on its own changes merged onto
          ``origin/develop`` (TKT-6), which CI checks, so a guard test is judged in that tree, never in the shared
          checkout. On 2027-01-01 T9.68 stopped in wave 3 on ``test_model_dict.py`` and ``test_broken_fixtures.py``,
          both failing only on T9.71's uncommitted tests and fixture folder (L-221).
        - A test file present in the tree runs alone. A path under ``tests/convention/`` that is no test file, or a
          test file of it the tree lacks, runs the convention suite, once for all of them. A path the tree lacks
          anywhere else is another ticket's file, which CI never sees: it passes, with ``ABSENT_REASON``.
    """

    TEST_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)test_[^/]*\.py$")
    ABSENT_REASON: ClassVar[str] = "absent from the ticket's own tree"
    NO_TEST_REASON: ClassVar[str] = "neither a test file nor a path under tests/convention/: no test to run"

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        packages: Optional[PythonPackages] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the guard checks.

        Args:
            runner (Optional[CheckCommands]): Runs pytest. Defaults to a new one.
            packages (Optional[PythonPackages]): The Python packages. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.packages = packages if packages else PythonPackages()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self, path: str, tree: Path, root: Path) -> str:
        """Return a guard's path relative to the repository, as the workflow or a worker wrote it.

        Args:
            path (str): The path, relative, or absolute under the main checkout or the tree.
            tree (Path): The tree of the ticket's own changes.
            root (Path): The main checkout.

        Returns:
            str: The path relative to the repository, in posix form, or the path as given when it is under neither.
        """
        given = Path(path.strip())
        for top in (tree, root):
            if given.is_absolute() and given.is_relative_to(top):
                return given.relative_to(top).as_posix()
        self.logger.debug("The guard %s is read as given.", path)
        return PurePosixPath(path.strip()).as_posix()

    def _target(self, name: str, tree: Path) -> str:
        """Return what pytest runs for a guard in the tree, or ``""`` when nothing is to run.

        Args:
            name (str): The guard, relative to the repository.
            tree (Path): The tree of the ticket's own changes.

        Returns:
            str: The test file itself, ``tests/convention``, or ``""``.
        """
        conventions = self.packages.CONVENTIONS
        present = (tree / name).exists()
        if self.TEST_FILE.search(name) and present:
            return name
        if name == conventions or name.startswith(f"{conventions}/"):
            return conventions
        self.logger.debug("%s runs no test in the tree: present %s.", name, present)
        return ""

    def _run(self, target: str, tree: Path) -> int:
        """Run pytest on one target in the tree, as CI's jobs run it.

        Args:
            target (str): The test file or folder.
            tree (Path): The tree of the ticket's own changes.

        Returns:
            int: pytest's exit code.
        """
        code, _ = self.runner.run(self.packages.pytest_command(target, tree), tree, env=PythonChecks.CI_ENVIRONMENT)
        self.logger.info("The guard target %s gave exit code %d in the ticket's own tree.", target, code)
        return code

    ############################
    # Publicly Exposed Methods #
    ############################

    def judge_guards(self, tree: Path, root: Path, paths: List[str]) -> JsonTypes.Object:
        """Run each guard test in the tree of the ticket's own changes and return what each gave.

        Args:
            tree (Path): The tree of the ticket's own changes, which may be the main checkout itself.
            root (Path): The main checkout.
            paths (List[str]): The guards, as the workflow names them.

        Returns:
            JsonTypes.Object: ``guards``, one entry per guard in the order given (``path``, ``target``, ``passed``,
                ``exit_code``, ``None`` when nothing ran, and ``reason``), and ``passed``, true when every one passed.

        Notes:
            - Each target runs once, however many guards it judges.
            - pytest's folder of a tree that is no clean tree is removed when the guards end (TKT-27).
        """
        exits: Dict[str, int] = {}
        guards: List[JsonTypes.Value] = []
        try:
            for path in dict.fromkeys(p.strip() for p in paths if p.strip()):
                name = self._name(path, tree, root)
                target = self._target(name, tree)
                if not target:
                    absent = not (tree / name).exists()
                    reason = self.ABSENT_REASON if absent else self.NO_TEST_REASON
                    guards.append({"path": path, "target": "", "passed": absent, "exit_code": None, "reason": reason})
                    continue
                if target not in exits:
                    exits[target] = self._run(target, tree)
                code = exits[target]
                outcome = "passes" if code == 0 else f"fails (exit code {code})"
                reason = f"{target} {outcome} on the ticket's own tree"
                guards.append(
                    {"path": path, "target": target, "passed": code == 0, "exit_code": code, "reason": reason}
                )
        finally:
            self.packages.trees.remove_run_pytest_temp(tree)
        passed = all(isinstance(g, dict) and g["passed"] is True for g in guards)
        self.logger.info("Judged %d guard tests in the ticket's own tree: passed %s.", len(guards), passed)
        return {"guards": guards, "passed": passed}

    def refused_guards(self, paths: List[str], reason: str) -> JsonTypes.Object:
        """Return every guard as not judged, for a tree that could not be made.

        Args:
            paths (List[str]): The guards, as the workflow names them.
            reason (str): Why no tree was made.

        Returns:
            JsonTypes.Object: The same shape as ``judge_guards``, every guard failing with ``reason``.
        """
        guards: List[JsonTypes.Value] = [
            {"path": path, "target": "", "passed": False, "exit_code": None, "reason": reason}
            for path in dict.fromkeys(p.strip() for p in paths if p.strip())
        ]
        self.logger.warning("%d guard tests were not judged: %s", len(guards), reason)
        return {"guards": guards, "passed": False}
