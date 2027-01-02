from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees


class PythonPackages:
    """The Python code of Harness-Scaffold: the engine package, the harness and CI scripts, and how pytest runs them.

    Attributes:
        ENGINE_SOURCE (str): The source folder of the engine package, the root package of the repository.
        ENGINE_TESTS (str): The tests of the engine, which mirror its source folder by folder.
        LAYERS (Tuple[str, ...]): The layers of the engine that hold one folder per feature (D54).
        HARNESS_TESTS (Tuple[str, ...]): The tests of the harness and of CI's scripts, which CI's harness job runs.
        CONVENTIONS (str): The tests of the rules of ``AGENT.md``, which judge the harness's code too.
        ASSERTIONS_IN_FULL (Tuple[str, ...]): The pytest options that print every failed assertion in full.
        trees (CleanTrees): Names the clean trees and the temporary folders of pytest beside them.
        logger (Logger): Logger instance.

    Notes:
        - The repository is one Python package, ``src/<package>/`` with its ``tests/`` beside it, so a change to
          ``src/<package>/<folder>/`` has the tests of ``tests/<folder>/`` as its own, and a change to
          ``src/<package>/<layer>/<folder>/`` those of ``tests/<layer>/<folder>/``.
        - The harness and CI scripts (``.claude/``, ``.github/scripts/``) have their tests in ``tests/harness`` and
          ``tests/ci``, which CI runs in its own job, apart from the engine's.
    """

    ENGINE_SOURCE: ClassVar[str] = "src"
    ENGINE_TESTS: ClassVar[str] = "tests"
    LAYERS: ClassVar[Tuple[str, ...]] = ("core", "engine", "extension", "module")
    HARNESS_TESTS: ClassVar[Tuple[str, ...]] = ("tests/harness", "tests/ci")
    CONVENTIONS: ClassVar[str] = "tests/convention"
    ASSERTIONS_IN_FULL: ClassVar[Tuple[str, ...]] = ("-o", "verbosity_assertions=2")

    def __init__(self, trees: Optional[CleanTrees] = None, logger: Optional[Logger] = None) -> None:
        """Create the packages.

        Args:
            trees (Optional[CleanTrees]): Names the clean trees. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.trees = trees if trees else CleanTrees()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def source_folders(self, root: Path) -> List[str]:
        """Return the source folders of a tree that mypy checks.

        Args:
            root (Path): The tree.

        Returns:
            List[str]: ``src`` when it exists, none otherwise.
        """
        found = [self.ENGINE_SOURCE] if (root / self.ENGINE_SOURCE).is_dir() else []
        self.logger.debug("Found %d source folders.", len(found))
        return found

    def test_folder_of(self, name: str, root: Path) -> Optional[str]:
        """Return the engine test folder that mirrors the folder of a changed source file.

        Args:
            name (str): The changed file, from the root of the repository.
            root (Path): The tree the checks run in.

        Returns:
            Optional[str]: ``tests/<folder>`` for ``src/<package>/<folder>/...``, and ``tests/<layer>/<folder>`` for
            a folder of a layer, when that test folder exists, else None.
        """
        parts = name.split("/")
        found = None
        depth = 2 if parts[2:3] and parts[2] in self.LAYERS else 1
        if len(parts) > 2 + depth and parts[0] == self.ENGINE_SOURCE:
            folder = "/".join([self.ENGINE_TESTS, *parts[2 : 2 + depth]])
            found = folder if (root / folder).is_dir() else None
        self.logger.debug("%s has the test folder %s.", name, found)
        return found

    def temp_folder(self, root: Path) -> Path:
        """Return the temporary folder of the checks of a tree, made if needed, which its checks' tools write in.

        Args:
            root (Path): The tree the checks run in.

        Returns:
            Path: ``pytest_temp`` beside a clean tree, removed with it, or ``run_pytest_temp`` for any other tree,
            removed by ``remove_run_pytest_temp`` when the checks end.

        Notes:
            - pytest keeps its ``--basetemp`` folders there, and the site checks their built site (TKT-27).
        """
        if root.name.startswith(self.trees.TREE_PREFIX):
            temp = self.trees.pytest_temp(root)
        else:
            temp = self.trees.run_pytest_temp(root)
        temp.mkdir(parents=True, exist_ok=True)
        self.logger.debug("The checks of %s keep their temporary files in %s.", root.name, temp.name)
        return temp

    def pytest_command(self, folder: str, root: Path, extras: Tuple[str, ...] = ()) -> List[str]:
        """Return the pytest command of a test folder.

        Args:
            folder (str): The test folder.
            root (Path): The tree the checks run in.
            extras (Tuple[str, ...]): More folders or options, such as ``--ignore=tests/harness``.

        Returns:
            List[str]: The command.

        Notes:
            - **pytest prints every assertion in full** (``ASSERTIONS_IN_FULL``, L-45), while ``-q`` keeps the progress
              short: under ``-q`` it cut the middle out of a convention test's list of offenders, so only the first and
              the last reached the fixers, one round after another (T1.40).
            - In a clean tree, pytest keeps its temporary files beside it (``pytest_temp``), never in
              ``/tmp/pytest-of-<user>``, so that they go with the tree; beside it rather than inside, so that no scan
              of the tree finds the files a test writes there (TKT-27). pytest makes its ``--basetemp`` folder but not
              the folders above it, so ``temp_folder`` makes the folder beside the tree.
            - **In any other tree, pytest keeps them in this run's own folder** (``run_pytest_temp``), never in the
              ``/tmp/pytest-of-<user>`` every pytest shares and prunes to its three newest folders (L-158).
        """
        command = ["uv", "run", "pytest", folder, "-q", "-n", "2", *self.ASSERTIONS_IN_FULL, *extras]
        command += ["--basetemp", str(self.temp_folder(root) / folder.replace("/", "-"))]
        self.logger.debug("The pytest command of %s has %d words.", folder, len(command))
        return command
