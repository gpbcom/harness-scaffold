from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from bootstrap_harness.checks.kinds.layout.folder_counts import FolderCounts
from bootstrap_harness.models.json_types import JsonTypes


class PlanFolderNames:
    """The check that no task of a plan writes a Python file in a folder the ``folder-names`` rule refuses (TKT-3).

    Attributes:
        RULE (str): The file of ``tests/convention/`` that holds the rule's judgement, the class ``FolderWord``.
        REPOSITORY (Path): The checkout the harness runs from, whose rule is applied.
        counts (FolderCounts): Loads the files of ``tests/convention/``.
        logger (Logger): Logger instance.

    Notes:
        - **A folder name the convention tests refuse is refused when the plan is checked, before its approval**
          (L-150): T9.04's approved plan gave K03 ``tests/packaging/windows/test_workflow.py``, ``folder-names``
          refused ``windows`` as not singular, the test-writer was blocked twice and the run stopped after 18 minutes.
        - **The rule is defined once:** its judgement (the folders it covers and the names it refuses, ``UNCOUNTABLE``
          included) is ``FolderWord`` of ``tests/convention/scanner/name/word.py``, which ``FolderNameScanner`` uses
          too, and its bases, ``SOURCE_FOLDER`` and ``TESTS_FOLDER``, are those of ``tests/convention/helpers.py``.
          Both files are loaded by their path from the harness's own checkout, so that the check and the rule always
          come from the same commit, whatever tree ``--root`` names.
        - As the rule, it judges the folders of a Python file only, below ``src/hscaffold/`` or ``tests/``, and leaves
          out the harness's tests, the broken fixtures, the ``templates`` data folders and the caches. A folder an
          entry ends with (``tests/x/``) holds no Python file yet: the entries of its files are judged when it does.
        - When the rule cannot be loaded, the check is skipped with a warning: a missing tool is no failure (TKT-13).
    """

    RULE: ClassVar[str] = "tests/convention/scanner/name/word.py"
    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[4]

    def __init__(self, counts: Optional[FolderCounts] = None, logger: Optional[Logger] = None) -> None:
        """Create the check of a plan's folder names.

        Args:
            counts (Optional[FolderCounts]): Loads the files of ``tests/convention/``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.counts = counts if counts else FolderCounts()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_folder_names(self, tasks: List[JsonTypes.Object]) -> List[str]:
        """Check the folders of every file a plan's tasks list against the ``folder-names`` rule.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the json block of ``PLAN.md``.

        Returns:
            List[str]: One problem per task and folder the rule refuses, naming the task, its first entry in that
            folder, the folder and why, or nothing.
        """
        try:
            helpers = self.counts.load_convention_rules(self.REPOSITORY)
            rule = self.counts.load_convention_rules(self.REPOSITORY, self.RULE)
        except (OSError, ImportError, SyntaxError) as error:
            self.logger.warning("The folder-names rule could not be loaded (%s): not checked.", type(error).__name__)
            return []
        word = rule.FolderWord((helpers.SOURCE_FOLDER, helpers.TESTS_FOLDER))
        problems: List[str] = []
        for task in tasks:
            files = task.get("files")
            seen: Set[str] = set()
            for entry in files if isinstance(files, list) else []:
                for folder in reversed(word.folders(entry) if isinstance(entry, str) else []):
                    problem = word.problem(folder)
                    if problem and folder not in seen:
                        seen.add(folder)
                        problems.append(
                            f"task {task.get('id')}: files entry {entry!r} puts a Python file in the folder "
                            f"{folder!r}, whose name {problem} (folder-names, AGENT.md): name each folder with one "
                            "singular word, and nest folders for several words."
                        )
        self.logger.debug("Checked the folder names of %d tasks: %d problems.", len(tasks), len(problems))
        return problems
