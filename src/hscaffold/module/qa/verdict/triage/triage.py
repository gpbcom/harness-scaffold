from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.module.qa.verdict.exception import SEVerdictTriageInvalid
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent
from hscaffold.module.qa.verdict.triage.tree.tree import TriageTree


class TriageStep:
    """Classifies every candidate with the triage tree, and asks the agent only where the tree needs it.

    Attributes:
        agent (TriageAgent): The triage agent.
        tree (TriageTree): The decision tree.
        logger (Logger): The logger of the class.

    Notes:
        - **A candidate whose answer is invalid twice is recorded as triage-failed, never as a bug.**
    """

    def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            agent (TriageAgent): The triage agent.
            tree (Optional[TriageTree]): The decision tree, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.agent = agent
        self.tree = tree if tree else TriageTree()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def triage(
        self,
        config: HarnessConfig,
        candidates: Sequence[TriageCandidate],
        delivered: Sequence[str],
        known_ids: Optional[Sequence[str]] = None,
    ) -> List[TriageOutcome]:
        """Classify the candidates, one at a time, in id order.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            candidates (Sequence[TriageCandidate]): The candidates to classify.
            delivered (Sequence[str]): The IDs of the specification items the release delivers.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            List[TriageOutcome]: The outcomes, sorted by candidate id.

        Raises:
            SEVerdictToolMissing: When there is no adapter to run the agent with.
        """
        outcomes: List[TriageOutcome] = []
        for candidate in sorted(candidates, key=lambda item: item.id):
            settled = self.tree.before(candidate)
            if settled is not None:
                self.logger.debug("Settled %s without the agent.", candidate.id)
                outcomes.append(settled)
                continue
            try:
                answer = await self.agent.ask(config, candidate, known_ids)
            except SEVerdictTriageInvalid as error:
                self.logger.warning("Triage of %s failed: %s.", candidate.id, type(error).__name__)
                outcomes.append(self.tree.failed(candidate))
                continue
            outcomes.append(self.tree.apply(candidate, answer, delivered))
        self.logger.info("Triaged %d candidates.", len(outcomes))
        return sorted(outcomes, key=lambda outcome: outcome.candidate)
