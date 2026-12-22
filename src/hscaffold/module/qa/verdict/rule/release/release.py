from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Mapping, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, ReleaseStatus, Severity
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome


class ReleaseStatusRule:
    """The release status rules of E-F8-03 (UC-F8-04, BR-F8-02).

    Attributes:
        logger (Logger): The logger of the rule.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the rule.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def status(
        self,
        verdicts: Mapping[str, PersonaVerdict],
        outcomes: Sequence[TriageOutcome],
        degraded: bool,
        aborted: bool,
    ) -> ReleaseStatus:
        """Decide the status of a release.

        Args:
            verdicts (Mapping[str, PersonaVerdict]): The verdict of each persona.
            outcomes (Sequence[TriageOutcome]): The triage outcomes.
            degraded (bool): Whether the run was degraded.
            aborted (bool): Whether the run was aborted.

        Returns:
            ReleaseStatus: The status, never ``PASS`` for a degraded run.
        """
        s1 = any(
            outcome.status is TriageStatus.CLASSIFIED
            and outcome.kind is FindingKind.BUG
            and outcome.severity is Severity.S1
            for outcome in outcomes
        )
        found = {verdicts[name] for name in sorted(verdicts)}
        if aborted:
            result = ReleaseStatus.ABORTED
        elif s1 or PersonaVerdict.NOT_USABLE in found:
            result = ReleaseStatus.BLOCKED
        elif PersonaVerdict.USABLE_WITH_WORKAROUNDS in found or degraded:
            result = ReleaseStatus.PASS_WITH_FINDINGS
        else:
            result = ReleaseStatus.PASS
        self.logger.debug("The release status is %s.", result.value)
        return result
