from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Mapping, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):
    """Factory that builds the run of a workflow pack.

    Attributes:
        pack (WorkflowPack): The pack whose steps run.
        performers (Dict[StepKind, StepPerformer]): A copy of the performers, by step kind.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None
    ) -> None:
        """Create the factory.

        Args:
            pack (WorkflowPack): The pack whose steps run.
            performers (Mapping[StepKind, StepPerformer]): The performer of each step kind.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.pack = pack
        self.performers: Dict[StepKind, StepPerformer] = dict(performers)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> WorkflowPackRun:
        """Build a new run of the pack.

        Returns:
            WorkflowPackRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating a run of the pack %s.", self.pack.name)
        return WorkflowPackRun(self.pack, self.performers)
