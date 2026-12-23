from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class WorkflowPackChoice:
    """Chooses the workflow pack of a project's tickets.

    Attributes:
        DEFAULT (ClassVar[str]): The pack of a project that names none.
        packs (WorkflowPackFile): The reader of the packs.
        logger (Logger): The logger of the choice.
    """

    DEFAULT: ClassVar[str] = "default"

    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the choice.

        Args:
            packs (Optional[WorkflowPackFile]): The reader of the packs, that of the shipped packs by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs if packs else WorkflowPackFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def name_for(self, config: Optional[OrchestratorConfig]) -> str:
        """Give the name of the workflow pack of a project.

        Args:
            config (Optional[OrchestratorConfig]): The ``orchestrator`` section of the project, if it has one.

        Returns:
            str: The pack the project names, ``DEFAULT`` when it names none.
        """
        if config is None or config.workflow is None:
            self.logger.debug("The project names no workflow pack, so it gets %s.", self.DEFAULT)
            return self.DEFAULT
        self.logger.debug("The project names the workflow pack %s.", config.workflow)
        return config.workflow

    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack:
        """Read the workflow pack of a project.

        Args:
            config (Optional[OrchestratorConfig]): The ``orchestrator`` section of the project, if it has one.

        Returns:
            WorkflowPack: The checked pack.

        Raises:
            SEWorkflowPackMissing: If there is no pack of that name.
            SEWorkflowPackUnreadable: If the pack cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the pack does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.

        Notes:
            - The errors of ``WorkflowPackFile.read``, which logs them, propagate unchanged.
        """
        pack = self.packs.read(self.name_for(config))
        self.logger.info("Chose the workflow pack %s.", pack.name)
        return pack
