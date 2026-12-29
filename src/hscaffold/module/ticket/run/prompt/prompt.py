from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class WorkerPrompt:
    """The prompts of the workers and of the integrator of a ticket run (UC-F5-04).

    Attributes:
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the templates below ``conf/templates``.
        WORKER_FILE (ClassVar[str]): The template of a worker, in ``conf/templates/ticket/run``.
        INTEGRATOR_FILE (ClassVar[str]): The template of the integrator, in ``conf/templates/ticket/run``.
        NONE (ClassVar[str]): The text of an empty interface or instruction.
        logger (Logger): The logger of the prompt.

    Notes:
        - **The text of a brief is never logged**, only the ticket and the task ids.
        - The untrusted values of a brief are neutralised by ``BriefRenderer`` before they fill it.
    """

    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "run")
    WORKER_FILE: ClassVar[str] = "worker.md"
    INTEGRATOR_FILE: ClassVar[str] = "integrator.md"
    NONE: ClassVar[str] = "none"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the prompt builder.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _template(self, file: str) -> Path:
        """Find a template of a ticket run in ``conf/templates/ticket/run``.

        Args:
            file (str): The name of the template.

        Returns:
            Path: The absolute path of the template.
        """
        return AppConfigFile().templates(*self.TEMPLATE_OWNER) / file

    ############################
    # Publicly Exposed Methods #
    ############################

    def worker(self, ticket_id: str, task: PlanTask, instruction: str = "") -> str:
        """Write the prompt of a worker.

        Args:
            ticket_id (str): The ticket.
            task (PlanTask): The task the worker does.
            instruction (str): What to correct from the previous run, empty on a first run.

        Returns:
            str: The prompt.
        """
        values = {
            "agent": task.agent,
            "ticket": ticket_id,
            "task": task.id,
            "title": task.title,
            "brief": task.brief,
            "files": "\n".join(f"- `{path}`" for path in task.files),
            "done-when": task.done_when,
            "interface": task.interface if task.interface else self.NONE,
            "instruction": instruction if instruction else self.NONE,
        }
        self.logger.debug("Wrote the prompt of task %s of %s.", task.id, ticket_id)
        return BriefRenderer().fill(self._template(self.WORKER_FILE), values)

    def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str:
        """Write the prompt of the integrator.

        Args:
            ticket_id (str): The ticket.
            task (PlanTask): The task whose patch does not apply.
            patch (str): The path of the patch that does not apply.
            owners (Dict[str, str]): The id of the task that owns each conflicting path.

        Returns:
            str: The prompt.
        """
        values = {
            "ticket": ticket_id,
            "task": task.id,
            "title": task.title,
            "patch": patch,
            "owners": "\n".join(f"- `{path}`, owned by {owner}" for path, owner in owners.items()),
        }
        self.logger.debug("Wrote the integrator prompt of task %s of %s.", task.id, ticket_id)
        return BriefRenderer().fill(self._template(self.INTEGRATOR_FILE), values)
