from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, Severity
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import FindingSource, TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome


class TriageTree:
    """Applies the decision tree of UC-F8-04 and its hard rules to a triage answer.

    Attributes:
        logger (Logger): The logger of the tree.

    Notes:
        - The tree is pure and deterministic, and asks no agent (BR-F8-02, BR-F8-03).
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the tree.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _outcome(self, candidate: TriageCandidate, answer: TriageAnswer, kind: FindingKind) -> TriageOutcome:
        """Build the classified outcome of a candidate.

        Args:
            candidate (TriageCandidate): The candidate that is settled.
            answer (TriageAnswer): The answer of the triage agent.
            kind (FindingKind): The kind the rules decided.

        Returns:
            TriageOutcome: The outcome, with a severity and intermittence only for a bug.
        """
        severity: Optional[Severity] = None
        intermittent = False
        if kind == FindingKind.BUG:
            severity = candidate.severity if candidate.severity is not None else answer.severity
            intermittent = candidate.intermittent
        self.logger.debug("Candidate %s is classified as %s.", candidate.id, kind.value)
        return TriageOutcome(
            candidate=candidate.id,
            status=TriageStatus.CLASSIFIED,
            kind=kind,
            persona=candidate.persona,
            severity=severity,
            impact=answer.impact,
            spec_refs=answer.spec_refs,
            quote=answer.quote,
            intermittent=intermittent,
        )

    def _undelivered(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> bool:
        """Tell whether every cited ID is missing from the manifest.

        Args:
            candidate (TriageCandidate): The candidate that is settled.
            answer (TriageAnswer): The answer of the triage agent.
            delivered (Sequence[str]): The IDs the manifest lists.

        Returns:
            bool: ``True`` when some ID is cited and none is delivered.
        """
        cited: List[str] = answer.spec_refs if answer.spec_refs else candidate.spec_refs
        undelivered = len(cited) > 0 and not any(ref in delivered for ref in cited)
        self.logger.debug("Candidate %s cites %d IDs, undelivered: %s.", candidate.id, len(cited), undelivered)
        return undelivered

    ############################
    # Publicly Exposed Methods #
    ############################

    def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]:
        """Settle a candidate without the triage agent.

        Args:
            candidate (TriageCandidate): The candidate to look at.

        Returns:
            Optional[TriageOutcome]: A test defect for a flaky script, else ``None``.
        """
        if candidate.source == FindingSource.SCRIPT and not candidate.reproduced:
            self.logger.debug("Candidate %s is a flaky script, a test defect.", candidate.id)
            return TriageOutcome(
                candidate=candidate.id,
                status=TriageStatus.CLASSIFIED,
                kind=FindingKind.TEST_DEFECT,
                persona=candidate.persona,
                spec_refs=candidate.spec_refs,
            )
        self.logger.debug("Candidate %s is left to the triage agent.", candidate.id)
        return None

    def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome:
        """Apply the hard rules to the answer of the triage agent.

        Args:
            candidate (TriageCandidate): The candidate that is settled.
            answer (TriageAnswer): The answer of the triage agent.
            delivered (Sequence[str]): The IDs the manifest lists.

        Returns:
            TriageOutcome: The outcome decided by the first rule that matches.
        """
        if not candidate.reproduced:
            self.logger.debug("Candidate %s was reproduced by no script.", candidate.id)
            return self._outcome(candidate, answer, FindingKind.USABILITY_ISSUE)
        match answer.kind:
            case FindingKind.TEST_DEFECT:
                return self._outcome(candidate, answer, FindingKind.TEST_DEFECT)
            case FindingKind.NOT_YET_DELIVERED:
                return self._outcome(candidate, answer, FindingKind.NOT_YET_DELIVERED)
            case FindingKind.BUG | FindingKind.AMBIGUITY if self._undelivered(candidate, answer, delivered):
                self.logger.debug("Candidate %s cites no delivered item.", candidate.id)
                return self._outcome(candidate, answer, FindingKind.NOT_YET_DELIVERED)
            case FindingKind.AMBIGUITY:
                return self._outcome(candidate, answer, FindingKind.AMBIGUITY)
            case FindingKind.USABILITY_ISSUE:
                return self._outcome(candidate, answer, FindingKind.USABILITY_ISSUE)
            case _:
                return self._outcome(candidate, answer, FindingKind.BUG)

    def failed(self, candidate: TriageCandidate) -> TriageOutcome:
        """Build the outcome of a triage that failed.

        Args:
            candidate (TriageCandidate): The candidate that is settled.

        Returns:
            TriageOutcome: An unclassified outcome, never a bug.
        """
        self.logger.warning("The triage of candidate %s failed.", candidate.id)
        return TriageOutcome(
            candidate=candidate.id, status=TriageStatus.TRIAGE_FAILED, kind=None, persona=candidate.persona
        )
