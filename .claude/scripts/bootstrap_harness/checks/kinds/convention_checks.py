from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.kinds.code_check import CodeCheck
from bootstrap_harness.checks.kinds.python_checks import PythonChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.ticket_checks import TicketChecks


class ConventionChecks(CodeCheck):
    """The convention tests alone, the one test run of a push run that reuses the verdict that passed (TKT-18).

    Attributes:
        NAME (str): The name of the check.
        packages (PythonPackages): The test folders and the pytest command.
        logger (Logger): Logger instance.

    Notes:
        ``origin/develop`` may have moved since the ticket's verdict: ``tests/convention`` judges the merged tree with
        the rules ``develop`` holds now, in minutes, and CI runs the whole suite on the merge before it is merged.
    """

    NAME: ClassVar[str] = "pytest conventions"

    def __init__(self, packages: Optional[PythonPackages] = None, logger: Optional[Logger] = None) -> None:
        """Create the convention checks.

        Args:
            packages (Optional[PythonPackages]): The Python packages. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.packages = packages if packages else PythonPackages()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Run ``tests/convention`` in the tree of the checks.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed, unused: every convention is judged on the whole tree.

        Notes:
            pytest's folder of this run is removed when the check ends, whatever its outcome (TKT-27).
        """
        folder = self.packages.CONVENTIONS
        if not (checks.root / folder).is_dir():
            checks.skip(self.NAME, f"no {folder} in the tree")
            return
        try:
            checks.check(
                self.NAME,
                self.packages.pytest_command(folder, checks.root),
                folder,
                env=PythonChecks.CI_ENVIRONMENT,
            )
        finally:
            self.packages.trees.remove_run_pytest_temp(checks.root)
        self.logger.debug("Checked the conventions for %s.", checks.ticket)
