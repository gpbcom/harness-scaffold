from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.scenario.enums import ScenarioStatus
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.count.count import FindingCount
from hscaffold.model.module.qa.verdict.coverage.coverage import VerdictCoverage
from hscaffold.model.module.qa.verdict.model import VerdictModel


class VerdictTally:
    """The counts and the coverage of a run, by the rules of E-F8-03 (UC-F8-04).

    Attributes:
        logger (Logger): The logger of the tally.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the tally.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rating(self, outcome: TriageOutcome) -> str:
        """Give the rating an outcome is counted under.

        Args:
            outcome (TriageOutcome): A classified outcome.

        Returns:
            str: The severity of a bug, the impact of a usability issue, else ``unrated``.
        """
        match outcome.kind:
            case FindingKind.BUG if outcome.severity is not None:
                return outcome.severity.value
            case FindingKind.USABILITY_ISSUE if outcome.impact is not None:
                return outcome.impact.value
            case _:
                return VerdictModel.UNRATED

    ############################
    # Publicly Exposed Methods #
    ############################

    def counts(self, outcomes: Sequence[TriageOutcome]) -> List[FindingCount]:
        """Count the classified outcomes by kind and rating.

        Args:
            outcomes (Sequence[TriageOutcome]): The triage outcomes.

        Returns:
            List[FindingCount]: One count per kind and rating, sorted by kind value then rating.
        """
        raw: Dict[Tuple[FindingKind, str], int] = {}
        for outcome in outcomes:
            if outcome.status is not TriageStatus.CLASSIFIED or outcome.kind is None:
                continue
            key = (outcome.kind, self._rating(outcome))
            raw[key] = raw.get(key, 0) + 1
        result = [
            FindingCount(kind=kind, rating=rating, count=raw[(kind, rating)])
            for kind, rating in sorted(raw, key=lambda item: (item[0].value, item[1]))
        ]
        self.logger.debug("Counted %d kinds and ratings of finding.", len(result))
        return result

    def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage:
        """Compute the delivered items that an accepted scenario covers.

        Args:
            scenarios (Sequence[QaScenario]): The scenarios.
            manifest (ReleaseManifest): The release manifest.

        Returns:
            VerdictCoverage: The covered and delivered counts.
        """
        delivered = set(manifest.delivers)
        cited = {
            ref for scenario in scenarios if scenario.status is ScenarioStatus.ACCEPTED for ref in scenario.spec_refs
        }
        covered = len(delivered & cited)
        self.logger.debug("%d of %d delivered items are covered.", covered, len(delivered))
        return VerdictCoverage(covered=covered, delivered=len(delivered))
