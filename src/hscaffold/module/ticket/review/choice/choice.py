from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class ReviewLensChoice:
    """Chooses the review lenses of a project's tickets.

    Attributes:
        packs (WorkflowPackChoice): The chooser of the project's workflow pack.
        logger (Logger): The logger of the choice.
    """

    def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None:
        """Create the choice.

        Args:
            packs (Optional[WorkflowPackChoice]): The chooser of the workflow pack, that of the shipped packs by
                default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs if packs else WorkflowPackChoice()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]:
        """Give the lenses the review of a project's ticket runs.

        Args:
            orchestrator (Optional[OrchestratorConfig]): The ``orchestrator`` section of the project, if it has one.

        Returns:
            List[ReviewLens]: The lenses of the pack's first reviewer step, or the specifications lens alone when the
                pack has no such step.

        Raises:
            SEWorkflowPackMissing: If there is no pack of that name.
            SEWorkflowPackUnreadable: If the pack cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the pack does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.

        Notes:
            - The errors of ``WorkflowPackChoice.choose``, logged where they are raised, propagate unchanged.
        """
        pack = self.packs.choose(orchestrator)
        review = next((step for step in pack.steps if step.agent_kind is AgentKind.REVIEWER), None)
        if review is None:
            chosen = [ReviewLens.SPECIFICATIONS]
            self.logger.debug("The workflow pack %s has no review step.", pack.name)
        else:
            chosen = review.review_lenses()
            self.logger.debug("The workflow pack %s reviews in the step %s.", pack.name, review.name)
        self.logger.info("Chose the review lenses %s.", ", ".join(lens.value for lens in chosen))
        return chosen
