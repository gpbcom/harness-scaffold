from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement


class PlanTaskPrompt:
    """Ask the person for each field of a task to add to the plan.

    Attributes:
        ANSWER_FROM (ClassVar[str]): What answers the questions without a terminal.
        console (TerminalConsole): The console to ask through.
        logger (Logger): The logger of the class.

    Notes:
        - The engine invents no title, brief or file: every field is typed by the person.
        - What the person types is never logged.
    """

    ANSWER_FROM: ClassVar[str] = "a terminal"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the prompt.

        Args:
            console (Optional[TerminalConsole]): The console to ask through, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.console = console if console else TerminalConsole()

    ############################
    # Internal Helpers Methods #
    ############################

    def _next_id(self, tasks: List[PlanTask]) -> str:
        """Build the id after the highest one of the tasks.

        Args:
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            str: The id, ``K`` and the number on two digits at least.
        """
        numbers = [int(task.id[1:]) for task in tasks]
        next_number = max(numbers) + 1 if numbers else 1
        self.logger.debug("Chose the next task number.")
        return f"K{next_number:02d}"

    def _split(self, line: str) -> List[str]:
        """Split a line on commas, stripped, with its backslashes as slashes.

        Args:
            line (str): The line typed.

        Returns:
            List[str]: The non-empty items.
        """
        items = [item.strip().replace("\\", "/") for item in line.split(",")]
        self.logger.debug("Split a line into %d items.", len(items))
        return [item for item in items if item]

    def _text(self, question: str, default: Optional[str] = None) -> str:
        """Ask one question answered with text.

        Args:
            question (str): The question.
            default (Optional[str]): The answer of an empty line, ``None`` for none.

        Returns:
            str: The answer.
        """
        return TextPrompt(self.console, question, self.ANSWER_FROM, default).ask()

    ############################
    # Publicly Exposed Methods #
    ############################

    def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask:
        """Ask for a task to add and build it.

        Args:
            tasks (List[PlanTask]): The tasks of the plan, left unchanged.
            requirement (str): The acceptance criterion the task covers.

        Returns:
            PlanTask: The task, not yet in the plan.

        Raises:
            SEInvalidPlanTaskException: As the task refuses a value.
            SETerminalNonInteractiveError: As the input ends before the last answer.
        """
        title = self._text("Title of the task")
        roles = sorted(PlanArrangement.AGENT_ROLES)
        agent = ChoicePrompt(self.console, "Agent", self.ANSWER_FROM, roles).ask()
        depends_on = self._split(self._text("Tasks it depends on, separated by commas", ""))
        files = self._split(self._text("Files it owns, separated by commas"))
        brief = self._text("What the task does")
        done_when = self._text("How it is accepted")
        task = PlanTask(
            id=self._next_id(tasks),
            title=title,
            agent=agent,
            depends_on=depends_on,
            files=files,
            brief=brief,
            done_when=done_when,
            covers=[requirement],
        )
        self.logger.info("Drafted task %s.", task.id)
        return task
