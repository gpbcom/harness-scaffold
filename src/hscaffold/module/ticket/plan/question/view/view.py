from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion


class PlanQuestionView(TerminalView[PlanQuestion]):
    """The view of one plan question: a question with its options, or one warning line.

    Attributes:
        LABELS (ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]): The label of each option, by kind.
        logger (Logger): The logger of the view.

    Notes:
        - **Nothing is printed but through the console.**
        - The first option is the recommended one (BR-F11-04).
    """

    LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]] = {
        PlanQuestionKind.REQUIREMENT: {
            PlanQuestionAnswer.ADD_TASK: "Add a task that covers it",
            PlanQuestionAnswer.ADD_COVERS: "Add it to the covers of a task",
            PlanQuestionAnswer.KEEP: "Leave it out, with a reason",
            PlanQuestionAnswer.OTHER: "Another answer (type it)",
        },
        PlanQuestionKind.DATA_MODEL: {
            PlanQuestionAnswer.CHANGE_FILE: "Change the data model page in this plan",
            PlanQuestionAnswer.KEEP: "Keep the plan as it is, and say why",
            PlanQuestionAnswer.OTHER: "Another answer (type it)",
        },
        PlanQuestionKind.COMPOSE_FILE: {
            PlanQuestionAnswer.CHANGE_FILE: "Change the one Compose file in this plan",
            PlanQuestionAnswer.KEEP: "Keep the plan as it is, and say why",
            PlanQuestionAnswer.OTHER: "Another answer (type it)",
        },
    }

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, question: PlanQuestion) -> None:
        """Print a plan question with its numbered options.

        Args:
            question (PlanQuestion): The question to print.
        """
        labels = self.LABELS[question.kind]
        self.console.text(f"Clarification (plan): {question.finding}")
        for number, option in enumerate(question.options, start=1):
            prefix = "(Recommended) " if number == 1 else ""
            self.console.write(f"  {number}. {prefix}{labels[option]}")
        self.logger.info("Printed a question about %s.", question.subject)

    def display_warning(self, question: PlanQuestion) -> None:
        """Print a plan question as one warning line, for a run with no terminal.

        Args:
            question (PlanQuestion): The question to print as a warning.
        """
        labels = self.LABELS[question.kind]
        first = labels[question.options[0]]
        others = ", ".join(labels[option] for option in question.options[1:])
        self.console.line(
            LineKind.WARNING,
            f"clarification (plan) {question.finding} Options: {first} (recommended), {others}.",
        )
        self.logger.info("Printed a warning about %s.", question.subject)
