from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.module.qa.bug.ledger.ledger import BugLedger


class RunFingerprints:
    """The fingerprints the bug ledger records for one run.

    Attributes:
        ledger (BugLedger): The bug ledger.
        logger (Logger): The logger of the reader.
    """

    def __init__(self, ledger: BugLedger, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            ledger (BugLedger): The bug ledger.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.ledger = ledger
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_run(self, run_id: str) -> List[str]:
        """List the fingerprints of the reports a run saw.

        Args:
            run_id (str): The ID of the run.

        Returns:
            List[str]: The fingerprints, unique and sorted.

        Notes:
            - ``SEBugLedgerUnreadable`` of the ledger is not caught, so that an unreadable ledger is never hidden.
        """
        found = sorted(
            {
                report.fingerprint
                for report in self.ledger.read_all()
                if any(occurrence.run == run_id for occurrence in report.occurrences)
            }
        )
        self.logger.info("The run %s has %d fingerprints in the ledger.", run_id, len(found))
        return found
