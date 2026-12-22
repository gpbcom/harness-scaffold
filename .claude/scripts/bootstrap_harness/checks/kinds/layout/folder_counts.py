from __future__ import annotations

# Standard library imports
import importlib.util
from logging import Logger, getLogger
from pathlib import Path
from types import ModuleType
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.checks.models.exceptions import SEConventionRulesError


class FolderCounts:
    """The count of the Python files of each folder that the folder limit of ``AGENT.md`` covers.

    Attributes:
        CONVENTION_RULES (str): The file of ``tests/convention/`` that sets the folder limit and the folders it covers.
        RULES_MODULE (str): The name a file of ``tests/convention/`` is loaded under.
        logger (Logger): Logger instance.

    Notes:
        The rule is read from ``tests/convention/helpers.py`` of the tree counted, so that it is the one that tree's
        tests enforce: the files under a package's source folder or under a test folder, ``__init__.py`` and
        ``conftest.py`` left out.
    """

    CONVENTION_RULES: ClassVar[str] = "tests/convention/helpers.py"
    RULES_MODULE: ClassVar[str] = "convention_rules"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the count.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load_convention_rules(self, root: Path, relative: str = CONVENTION_RULES) -> ModuleType:
        """Load a file of ``tests/convention/`` of a tree, by default ``helpers.py``, which sets the folder limit.

        Args:
            root (Path): The tree.
            relative (str): The file of ``tests/convention/`` to load, from the tree's root: ``helpers.py`` by default,
                or another file that imports nothing of the repository, such as the ``folder-names`` rule's
                ``FolderWord`` (L-150).

        Returns:
            ModuleType: The loaded module.

        Raises:
            SEConventionRulesError: When no loader exists for the file.
        """
        spec = importlib.util.spec_from_file_location(self.RULES_MODULE, root / relative)
        if spec is None or spec.loader is None:
            self.logger.error("No loader for %s.", root / relative)
            raise SEConventionRulesError(root / relative)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def python_file_counts(self, paths: List[str], root: Path) -> Dict[str, List[str]]:
        """Return the Python files of each folder the folder limit covers, as ``tests/convention/`` counts them.

        Args:
            paths (List[str]): The files of the tree.
            root (Path): The tree, whose rules are read.

        Returns:
            Dict[str, List[str]]: The Python files of each covered folder, by folder.
        """
        rules = self.load_convention_rules(root)
        globs = [*rules.SOURCE_GLOBS, *rules.TEST_GLOBS]
        folders: Dict[str, List[str]] = {}
        for path in paths:
            parts = Path(path).parts
            if not path.endswith(".py") or parts[-1] in rules.FOLDER_LIMIT_IGNORES:
                continue
            covered = any(
                len(parts) > pattern.count("/") + 1 and Path(*parts[: pattern.count("/") + 1]).match(pattern)
                for pattern in globs
            )
            if covered:
                folders.setdefault(str(Path(path).parent), []).append(path)
        self.logger.debug("Counted the Python files of %d folders.", len(folders))
        return folders
