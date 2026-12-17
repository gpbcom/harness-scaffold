from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker


class TaskWorkerFactory(RunnableFactory[TaskWorker]):
    """Factory that builds the worker of one task.

    Attributes:
        root (Path): The main checkout.
        ticket_id (str): The identifier of the ticket.
        task (PlanTask): The task to run.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        load (TicketTestLoad): What checks that the tests of a test-writer load.
        instruction (str): The instruction added to the prompt.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        task: PlanTask,
        adapter: AiToolAdapter,
        load: TicketTestLoad,
        instruction: str = "",
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The identifier of the ticket.
            task (PlanTask): The task to run.
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            load (TicketTestLoad): What checks that the tests of a test-writer load.
            instruction (str): The instruction added to the prompt.
            logger (Optional[Logger]): Logger to use, a module logger when omitted.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.task = task
        self.adapter = adapter
        self.load = load
        self.instruction = instruction
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TaskWorker:
        """Build a new worker.

        Returns:
            TaskWorker: A new worker, not yet initialised.
        """
        self.logger.debug("Creating the worker of task %s.", self.task.id)
        return TaskWorker(self.root, self.ticket_id, self.task, self.adapter, self.load, self.instruction)
