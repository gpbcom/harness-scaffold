from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Mapping, Optional, Sequence

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord


class VerdictRecordBuilder:
    """Build the verdict record of a done check from its report (REQ-T06-12).

    Attributes:
        logger (Logger): The logger of the builder.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def status_of(self, verdict: DoneVerdict) -> CheckStatus:
        """Give the status of a check in the verdict file.

        Args:
            verdict (DoneVerdict): The verdict of the check.

        Returns:
            CheckStatus: ``PASSED``, ``SKIPPED``, ``TIMED_OUT`` or ``FAILED``.

        Notes:
            - A failed check with no exit code and an evidence is what the done gate writes on a timeout.
        """
        match verdict.status:
            case DoneStatus.PASSED:
                return CheckStatus.PASSED
            case DoneStatus.NOT_APPLICABLE:
                return CheckStatus.SKIPPED
            case _:
                if verdict.exit_code is None and verdict.evidence:
                    return CheckStatus.TIMED_OUT
                return CheckStatus.FAILED

    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck:
        """Give the check of one verdict, as the verdict file holds it.

        Args:
            verdict (DoneVerdict): The verdict of the check.
            command (Sequence[str]): The argument list of the check.
            output (Optional[str]): The relative POSIX path of the check's output.

        Returns:
            VerdictCheck: The check.
        """
        return VerdictCheck(
            name=verdict.name,
            command=list(command),
            exit_code=verdict.exit_code,
            status=self.status_of(verdict),
            output=output,
            reason=verdict.reason,
            failures=list(verdict.failures),
        )

    def verdict(self, check: VerdictCheck) -> DoneVerdict:
        """Turn a check of the verdict file back into a verdict.

        Args:
            check (VerdictCheck): The check.

        Returns:
            DoneVerdict: The verdict, with no evidence.
        """
        match check.status:
            case CheckStatus.PASSED:
                status = DoneStatus.PASSED
            case CheckStatus.SKIPPED:
                status = DoneStatus.NOT_APPLICABLE
            case CheckStatus.FAILED | CheckStatus.TIMED_OUT:
                status = DoneStatus.FAILED
        self.logger.debug("The check %s gives a verdict that is %s.", check.name, status.value)
        return DoneVerdict(
            name=check.name,
            status=status,
            exit_code=check.exit_code,
            reason=check.reason,
            failures=list(check.failures),
        )

    def build(
        self,
        report: DoneReport,
        commands: Mapping[str, Sequence[str]],
        outputs: Mapping[str, str],
        code: Optional[str] = None,
        files: Optional[Sequence[str]] = None,
        base_commit: Optional[str] = None,
        suite: Optional[str] = None,
        run: Optional[str] = None,
    ) -> VerdictRecord:
        """Build the record of a report, one check per verdict in order.

        Args:
            report (DoneReport): The report of the done check.
            commands (Mapping[str, Sequence[str]]): The argument list of each check, by name.
            outputs (Mapping[str, str]): The relative POSIX path of each check's output, by name.
            code (Optional[str]): The fingerprint of the code files judged.
            files (Optional[Sequence[str]]): The paths the fingerprint covers, none when ``None``.
            base_commit (Optional[str]): The commit the checked tree started at.
            suite (Optional[str]): The fingerprint of the check suite that ran.
            run (Optional[str]): The identifier of the run that gave the report.

        Returns:
            VerdictRecord: The record, reusing no earlier verdict.

        Raises:
            SEVerdictRecordInvalidSuite: When ``suite`` is not a fingerprint.
            SEVerdictRecordInvalidRun: When ``run`` is not a run identifier.
        """
        checks = [
            self.check(verdict, commands.get(verdict.name, []), outputs.get(verdict.name))
            for verdict in report.verdicts
        ]
        self.logger.debug(
            "Built the verdict of %s with %d checks, suite %s and run %s.", report.ticket, len(checks), suite, run
        )
        return VerdictRecord(
            ticket=report.ticket,
            passed=report.passed,
            checks=checks,
            code=code,
            files=list(files or []),
            base_commit=base_commit,
            suite=suite,
            run=run,
        )
