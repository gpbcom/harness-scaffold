from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepUnperformed
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class WorkflowPackRun(AsyncRunnable):
    """The run of one workflow pack, each step through the performer of its kind (REQ-T06-14, D43).

    Attributes:
        pack (WorkflowPack): The pack whose steps run.
        performers (Dict[StepKind, StepPerformer]): A copy of the performers, by step kind.
        done (List[str]): The names of the steps performed, in order.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None
    ) -> None:
        """Create the run.

        Args:
            pack (WorkflowPack): The pack whose steps run.
            performers (Mapping[StepKind, StepPerformer]): The performer of each step kind.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.pack = pack
        self.performers: Dict[StepKind, StepPerformer] = dict(performers)
        self.done: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check that every step kind of the pack has a performer, before anything is performed.

        Raises:
            SEWorkflowPackStepUnperformed: If a kind of the pack has no performer.
        """
        for kind in self.pack.kinds():
            if kind not in self.performers:
                self.logger.error("The pack %s has no performer for step kind %s.", self.pack.name, kind.value)
                raise SEWorkflowPackStepUnperformed(
                    f"No performer for step kind {kind.value}.",  # noqa: E501
                    "Must give a performer for each step kind of the pack.",
                )
        self.logger.debug("Every step kind of the pack %s has a performer.", self.pack.name)

    async def run(self) -> None:
        """Perform each step of the pack in order, stopping at the first one that fails."""
        for step in self.pack.steps:
            self.logger.debug("Performing the step %s.", step.name)
            await self.performers[step.kind].perform(step)
            self.done.append(step.name)
            self.logger.info("Performed the step %s of the pack %s.", step.name, self.pack.name)

    async def close(self) -> None:
        """Release nothing, so that it is safe after a failed or partial ``initialize``."""
        self.logger.debug("Closed the run of the pack %s.", self.pack.name)
