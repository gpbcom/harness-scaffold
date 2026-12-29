from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict


class CommitVerdictRule:
    """The QA part of BR-F6-09, the verdict of the fix of one commit.

    Attributes:
        logger (Logger): The logger of the rule.

    Notes:
        - Pure and deterministic, and it starts nothing (BR-F8-02).
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the rule.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, verdict: RunVerdict, new: List[str]) -> CommitVerdictReason:
        """Give the reason of a run that has a verdict.

        Args:
            verdict (RunVerdict): The verdict of the run.
            new (List[str]): The fingerprints the baseline run did not have.

        Returns:
            CommitVerdictReason: The reason.
        """
        match verdict.release_status:
            case ReleaseStatus.ABORTED:
                reason = CommitVerdictReason.ABORTED
            case ReleaseStatus.BLOCKED:
                reason = CommitVerdictReason.BLOCKED
            case ReleaseStatus.PASS:
                reason = CommitVerdictReason.PASS
            case ReleaseStatus.PASS_WITH_FINDINGS if verdict.degraded:
                reason = CommitVerdictReason.DEGRADED
            case ReleaseStatus.PASS_WITH_FINDINGS if new:
                reason = CommitVerdictReason.NEW_FINDING
            case ReleaseStatus.PASS_WITH_FINDINGS:
                reason = CommitVerdictReason.KNOWN_FINDINGS
        self.logger.debug("The release status %s gives the reason %s.", verdict.release_status.value, reason.value)
        return reason

    ############################
    # Publicly Exposed Methods #
    ############################

    def not_set_up(self, commit: str) -> CommitVerdict:
        """Give the verdict of a commit when the fleet is not set up.

        Args:
            commit (str): The commit.

        Returns:
            CommitVerdict: A verdict that does not pass.
        """
        self.logger.warning("The QA fleet is not set up, so the commit %s does not pass.", commit)
        return CommitVerdict(commit=commit, passed=False, reason=CommitVerdictReason.NOT_SET_UP)

    def judge(
        self,
        commit: str,
        verdict: Optional[RunVerdict],
        fingerprints: Sequence[str],
        baseline: Optional[Sequence[str]],
        build: Optional[str] = None,
    ) -> CommitVerdict:
        """Judge the fix of one commit from the run of the fleet.

        Args:
            commit (str): The commit.
            verdict (Optional[RunVerdict]): The verdict of the run, ``None`` when none was read.
            fingerprints (Sequence[str]): The fingerprints of the run.
            baseline (Optional[Sequence[str]]): The fingerprints of the run on the head before the fix,
                ``None`` when there was no such run.
            build (Optional[str]): The build identifier.

        Returns:
            CommitVerdict: The verdict, passing only on ``pass`` or on findings the baseline already had.
        """
        new: List[str] = []
        if verdict is None:
            self.logger.debug("No verdict was read for the commit %s.", commit)
            reason = CommitVerdictReason.ABORTED
        else:
            new = sorted(set(fingerprints) - set(baseline or []))
            reason = self._reason(verdict, new)
        result = CommitVerdict(
            commit=commit,
            passed=reason in (CommitVerdictReason.PASS, CommitVerdictReason.KNOWN_FINDINGS),
            reason=reason,
            release_status=None if verdict is None else verdict.release_status,
            run_id=None if verdict is None else verdict.run_id,
            build=build,
            new_fingerprints=new if reason is CommitVerdictReason.NEW_FINDING else [],
        )
        self.logger.info("Judged the commit %s: %s.", commit, reason.value)
        return result
