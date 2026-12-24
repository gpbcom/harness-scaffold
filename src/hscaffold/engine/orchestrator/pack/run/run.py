from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.pack.check.capability.capability import PackCapabilityCheck
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepUnperformed
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


class WorkflowPackRun(AsyncRunnable):
    """The run of one workflow pack, each step through the performer of its kind (REQ-T06-14, D43).

    Attributes:
        pack (WorkflowPack): The pack whose steps run.
        performers (Dict[StepKind, StepPerformer]): A copy of the performers, by step kind.
        adapter (Optional[AiToolAdapter]): The adapter of the AI coding tool, when one is given.
        lacks (List[Lack]): What the pack needs and the tool lacks, empty until ``initialize``.
        done (List[str]): The names of the steps performed, in order.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        pack: WorkflowPack,
        performers: Mapping[StepKind, StepPerformer],
        adapter: Optional[AiToolAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            pack (WorkflowPack): The pack whose steps run.
            performers (Mapping[StepKind, StepPerformer]): The performer of each step kind.
            adapter (Optional[AiToolAdapter]): The adapter of the AI coding tool the pack runs on. Without one,
                no capability is checked.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.pack = pack
        self.performers: Dict[StepKind, StepPerformer] = dict(performers)
        self.adapter = adapter
        self.lacks: List[Lack] = []
        self.done: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check the performers, then the tool when there is an adapter, before anything is performed.

        Raises:
            SEWorkflowPackStepUnperformed: If a kind of the pack has no performer.
            SEWorkflowPackCheckHeadlessMissing: If the pack needs a headless mode that the tool of the adapter lacks.
        """
        for kind in self.pack.kinds():
            if kind not in self.performers:
                self.logger.error("The pack %s has no performer for step kind %s.", self.pack.name, kind.value)
                raise SEWorkflowPackStepUnperformed(
                    f"No performer for step kind {kind.value}.",  # noqa: E501
                    "Must give a performer for each step kind of the pack.",
                )
        self.logger.debug("Every step kind of the pack %s has a performer.", self.pack.name)
        if self.adapter is not None:
            self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack)
            self.logger.info("The pack %s runs with %d lacks of its tool.", self.pack.name, len(self.lacks))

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
