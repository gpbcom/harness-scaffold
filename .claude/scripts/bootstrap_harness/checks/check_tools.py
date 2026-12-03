from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.failures.environment_failures import EnvironmentFailures
from bootstrap_harness.checks.kinds.layout.folder_counts import FolderCounts
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.trees.clean_trees import CleanTrees


class CheckTools:
    """The parts of the verifier's checks that the SubagentStop hook reuses, so that both judge a change alike.

    Attributes:
        runner (CheckCommands): Runs the commands.
        repository (CheckRepository): Reads the repository, its open tickets and their files.
        trees (CleanTrees): Makes, removes and sweeps the clean trees.
        failures (EnvironmentFailures): Tells a failure of the environment from one of the code.
        packages (PythonPackages): The Python packages and their test folders.
        counts (FolderCounts): Counts the Python files of each folder.
        logger (Logger): Logger instance.

    Notes:
        The hook read ``checks.py`` by its path before the script was converted (TKT-33), as one module; these are
        the classes it called through that module.
    """

    def __init__(self, runner: Optional[CheckCommands] = None, logger: Optional[Logger] = None) -> None:
        """Create the parts, sharing one runner.

        Args:
            runner (Optional[CheckCommands]): Runs the commands. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.repository = CheckRepository(self.runner)
        self.trees = CleanTrees(self.runner, self.repository)
        self.failures = EnvironmentFailures()
        self.packages = PythonPackages(self.trees)
        self.counts = FolderCounts()
        self.logger = logger if logger else getLogger(__name__)
