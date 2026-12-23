from __future__ import annotations

# Standard library imports
from glob import escape
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, cast

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable
from hscaffold.module.qa.replay.exception import (
    SEReplayFingerprintUnknown,
    SEReplayScenarioMissing,
    SEReplayScriptMissing,
)


class ReplayFinding:
    """A finding of the ledger to replay, with the check that its script and its scenario still exist (UC-F8-06).

    Attributes:
        SCENARIO_SUFFIX (ClassVar[str]): The suffix of a scenario file.
        project (Path): The folder of the project, which the script paths are relative to.
        ledger (BugLedger): The ledger of the bug reports.
        scenarios (Path): The folder of the scenarios, one sub-folder per release.
        logger (Logger): The logger of the finding.

    Notes:
        - **No value of the finding is logged**, only its fingerprint.
    """

    SCENARIO_SUFFIX: ClassVar[str] = ".yaml"

    def __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader of the findings.

        Args:
            project (Path): The folder of the project.
            ledger (BugLedger): The ledger of the bug reports.
            scenarios (Path): The folder of the scenarios.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project = project
        self.ledger = ledger
        self.scenarios = scenarios
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def report(self, fingerprint: str) -> BugReport:
        """Read the report of a fingerprint from the ledger.

        Args:
            fingerprint (str): The fingerprint.

        Returns:
            BugReport: The report.

        Raises:
            SEReplayFingerprintUnknown: If the ledger holds no file for the fingerprint.
            SEBugLedgerUnreadable: If the ledger file cannot be read or is refused.
        """
        report = self.ledger.read(fingerprint)
        if report is None:
            self.logger.error("No finding has the fingerprint %s.", fingerprint)
            raise SEReplayFingerprintUnknown(
                f"The ledger holds no finding with the fingerprint {fingerprint}.",
                "Check the fingerprint, then run the command again.",
            )
        self.logger.info("Read the finding %s.", report.fingerprint)
        return report

    def script(self, report: BugReport) -> Path:
        """Find the script of a finding in the project.

        Args:
            report (BugReport): The report of the finding.

        Returns:
            Path: The script.

        Raises:
            SEReplayScriptMissing: If the finding names no script, or the file does not exist.
        """
        if report.script is None:
            self.logger.error("The finding %s names no script.", report.fingerprint)
            raise SEReplayScriptMissing(
                f"The finding {report.fingerprint} of the scenario {report.scenario} has no script.",
                "Run the scenario again to write its script, then replay the finding.",
            )
        path = self.project / report.script
        if not path.is_file():
            self.logger.error("The script of the finding %s is missing.", report.fingerprint)
            raise SEReplayScriptMissing(
                f"The script {report.script} of the finding {report.fingerprint} is missing.",
                "Restore the script, then run the command again.",
            )
        self.logger.debug("Found the script of the finding %s.", report.fingerprint)
        return path

    def scenario(self, report: BugReport) -> QaScenario:
        """Read the scenario of a finding, the first in sorted order among the releases.

        Args:
            report (BugReport): The report of the finding.

        Returns:
            QaScenario: The scenario.

        Raises:
            SEReplayScenarioMissing: If no scenario file exists, or the first cannot be read or is refused.
        """
        paths = sorted(self.scenarios.glob("*/" + escape(report.scenario) + self.SCENARIO_SUFFIX))
        if not paths:
            self.logger.error("The scenario of the finding %s is missing.", report.fingerprint)
            raise SEReplayScenarioMissing(
                f"The scenario of the finding {report.fingerprint} is no longer in the project.",
                "Restore the scenario, then run the command again.",
            )
        try:
            loaded = FleetContract(ContractName.SCENARIO).read(paths[0])
        except (SEQaContractUnreadable, SEQaContractInvalid) as error:
            self.logger.error(
                "The scenario of the finding %s cannot be used: %s.", report.fingerprint, type(error).__name__
            )
            raise SEReplayScenarioMissing(
                f"The scenario of the finding {report.fingerprint} cannot be used ({type(error).__name__}).",
                "Repair or restore the scenario, then run the command again.",
            ) from error
        self.logger.info("Read the scenario of the finding %s.", report.fingerprint)
        return cast(QaScenario, loaded)
