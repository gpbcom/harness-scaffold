from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEInvalidPlanTaskException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from hscaffold.module.ticket.pack.selection.selection import TicketPackSelection
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.question.detection.detection import PlanQuestionDetection
from hscaffold.module.ticket.plan.question.task.task import PlanTaskPrompt
from hscaffold.module.ticket.plan.question.view.view import PlanQuestionView
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class PlanQuestionReview:
    """Show the plan questions, ask them one at a time, and apply only what the person confirms (BR-F5-14, D47).

    Attributes:
        TICKET_FILE (ClassVar[str]): The name of the ticket page in the ticket's folder.
        ANSWER_FROM (ClassVar[str]): What answers the questions without a terminal.
        QUESTION (ClassVar[str]): The question that asks which option the person chooses.
        CONFIRM (ClassVar[str]): The question that asks whether to apply an answer.
        UNCHANGED (ClassVar[str]): The sentence that says nothing was written.
        APPLIED_EVENT (ClassVar[str]): The event written when an answer changed the plan.
        KEPT_EVENT (ClassVar[str]): The event written when the plan is kept as it is.
        root (Path): The project root.
        folder (Path): The ticket's folder, which holds ``TICKET.md`` and ``PLAN.md``.
        console (TerminalConsole): The console to ask through.
        detection (PlanQuestionDetection): The detection of the questions.
        view (PlanQuestionView): The view of a question.
        plan (TicketPlanFile): The plan file.
        progress (TicketProgressFile): The progress file.
        logger (Logger): The logger of the class.

    Notes:
        - **It never writes the approval line, and never logs what the person typed.**
        - An answer is written only after ``ConfirmAnswer.YES``.
        - **A plan written again keeps the workflow pack it records** (BR-F5-12). When that pack cannot be used,
          nothing is written.
    """

    TICKET_FILE: ClassVar[str] = "TICKET.md"
    ANSWER_FROM: ClassVar[str] = "a terminal"
    QUESTION: ClassVar[str] = "Your answer"
    CONFIRM: ClassVar[str] = "Apply this answer?"
    UNCHANGED: ClassVar[str] = "The plan is unchanged."
    APPLIED_EVENT: ClassVar[str] = "Plan question applied: {key}: {edit}"
    KEPT_EVENT: ClassVar[str] = "Plan question kept: {key}: {reason}"

    def __init__(
        self,
        root: Path,
        folder: Path,
        console: Optional[TerminalConsole] = None,
        detection: Optional[PlanQuestionDetection] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the review.

        Args:
            root (Path): The project root.
            folder (Path): The ticket's folder.
            console (Optional[TerminalConsole]): The console to ask through, a new one when ``None``.
            detection (Optional[PlanQuestionDetection]): The detection, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)
        self.console = console if console else TerminalConsole()
        self.detection = detection if detection else PlanQuestionDetection(root)
        self.view = PlanQuestionView(self.console)
        self.plan = TicketPlanFile(folder)
        self.progress = TicketProgressFile(folder)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, question: str, default: Optional[str] = None) -> str:
        """Ask one question answered with text.

        Args:
            question (str): The question.
            default (Optional[str]): The answer of an empty line, ``None`` for none.

        Returns:
            str: The answer.
        """
        return TextPrompt(self.console, question, self.ANSWER_FROM, default).ask()

    def _choice(self, question: str, values: List[str]) -> str:
        """Ask one question answered with one of the values.

        Args:
            question (str): The question.
            values (List[str]): The values offered.

        Returns:
            str: The value chosen.
        """
        return ChoicePrompt(self.console, question, self.ANSWER_FROM, values).ask()

    def _task_of(self, tasks: List[PlanTask], task_id: str, update: Dict[str, List[str]]) -> List[PlanTask]:
        """Change one task of the list.

        Args:
            tasks (List[PlanTask]): The tasks of the plan.
            task_id (str): The id of the task to change.
            update (Dict[str, List[str]]): The fields to replace.

        Returns:
            List[PlanTask]: The tasks, the one with that id copied with the update.
        """
        self.logger.debug("Changed task %s.", task_id)
        return [task.model_copy(update=update) if task.id == task_id else task for task in tasks]

    def _add_covers(self, question: PlanQuestion, tasks: List[PlanTask]) -> Tuple[List[PlanTask], str]:
        """Add the requirement to the covers of a task the person chooses.

        Args:
            question (PlanQuestion): The question.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            Tuple[List[PlanTask], str]: The changed tasks and the edit text.
        """
        task_id = self._choice("Task that covers it", [task.id for task in tasks])
        covers = next(task.covers for task in tasks if task.id == task_id)
        changed = self._task_of(tasks, task_id, {"covers": [*covers, question.subject]})
        self.logger.debug("Chose a task to cover a requirement.")
        return changed, f"{task_id} covers {question.subject}."

    def _add_task(self, question: PlanQuestion, tasks: List[PlanTask]) -> Tuple[List[PlanTask], str]:
        """Add the task the person describes.

        Args:
            question (PlanQuestion): The question.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            Tuple[List[PlanTask], str]: The tasks with the new one last, and the edit text.

        Raises:
            SEInvalidPlanTaskException: As the task refuses a value.
        """
        task = PlanTaskPrompt(self.console).draft(tasks, question.subject)
        self.logger.debug("Drafted task %s.", task.id)
        return [*tasks, task], f"{task.id} is added and covers {question.subject}."

    def _change_file(self, question: PlanQuestion, tasks: List[PlanTask]) -> Tuple[List[PlanTask], str]:
        """Add a file to the files of a task.

        Args:
            question (PlanQuestion): The question.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            Tuple[List[PlanTask], str]: The changed tasks and the edit text.
        """
        if len(question.task_ids) == 1:
            task_id = question.task_ids[0]
        else:
            task_id = self._choice("Task that changes it", question.task_ids)
        path = self._text("File to change", question.target).replace("\\", "/")
        files = next(task.files for task in tasks if task.id == task_id)
        changed = self._task_of(tasks, task_id, {"files": files if path in files else [*files, path]})
        self.logger.debug("Chose a file to change.")
        return changed, f"{task_id} also changes {path}."

    def _arranged(
        self, question: PlanQuestion, answer: PlanQuestionAnswer, tasks: List[PlanTask]
    ) -> Optional[Tuple[List[PlanTask], str, List[str]]]:
        """Build the plan an answer gives, with its edit text and its moves.

        Args:
            question (PlanQuestion): The question.
            answer (PlanQuestionAnswer): The answer chosen, ``ADD_COVERS``, ``ADD_TASK`` or ``CHANGE_FILE``.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            Optional[Tuple[List[PlanTask], str, List[str]]]: The tasks, the edit text and one sentence per move, or
                ``None`` when the answer cannot be applied, which is then said to the person.
        """
        try:
            match answer:
                case PlanQuestionAnswer.ADD_COVERS:
                    changed, edit = self._add_covers(question, tasks)
                case PlanQuestionAnswer.ADD_TASK:
                    changed, edit = self._add_task(question, tasks)
                case _:
                    changed, edit = self._change_file(question, tasks)
            arranged, moves = PlanArrangement().arrange(changed)
        except (SEGraphError, SEInvalidPlanTaskException) as error:
            self.logger.warning("An answer could not be applied: %s.", type(error).__name__)
            self.console.line(LineKind.WARNING, f"The answer cannot be applied: {error.cause} {self.UNCHANGED}")
            return None
        return arranged, edit, moves

    def _confirmed(self) -> bool:
        """Ask whether to apply the answer.

        Returns:
            bool: ``True`` only for a yes, and anything else says that the plan is unchanged.
        """
        answer = ConfirmPrompt(self.console, self.CONFIRM, self.ANSWER_FROM, default=False).ask()
        if answer == ConfirmAnswer.YES:
            return True
        self.console.line(LineKind.INFORMATION, self.UNCHANGED)
        self.logger.info("The person did not confirm the answer.")
        return False

    def _edit(self, question: PlanQuestion, answer: PlanQuestionAnswer, title: str) -> bool:
        """Apply an answer that changes the plan, once confirmed.

        Args:
            question (PlanQuestion): The question.
            answer (PlanQuestionAnswer): The answer chosen.
            title (str): The title of the ticket.

        Returns:
            bool: ``True`` when the plan was written.
        """
        result = self._arranged(question, answer, self.plan.tasks())
        if result is None:
            return False
        arranged, edit, moves = result
        self.console.text(edit)
        for move in moves:
            self.console.text(move)
        if not self._confirmed():
            return False
        try:
            pack = TicketPackSelection(self.root, self.console).recorded(self.plan)
        except SETicketPackRefused as error:
            self.logger.warning("An answer could not be applied: %s.", type(error).__name__)
            self.console.line(LineKind.WARNING, f"The answer cannot be applied: {error.cause} {self.UNCHANGED}")
            return False
        self.plan.write(title, arranged, pack if pack.name != WorkflowPackChoice.DEFAULT else None)
        self.progress.add_event(self.APPLIED_EVENT.format(key=question.key, edit=edit))
        self.logger.info("Applied an answer to the question %s.", question.key)
        return True

    def _keep(self, question: PlanQuestion) -> bool:
        """Keep the plan as it is, with the reason in PROGRESS.md, once confirmed.

        Args:
            question (PlanQuestion): The question.

        Returns:
            bool: Always ``False``, as the plan is never written.
        """
        reason = self._text("Reason")
        self.console.text("The plan is kept as it is, and the reason goes to PROGRESS.md.")
        if self._confirmed():
            self.progress.add_event(self.KEPT_EVENT.format(key=question.key, reason=reason))
            self.logger.info("Kept the plan for the question %s.", question.key)
        return False

    def _other(self) -> bool:
        """Take a free answer, which changes nothing.

        Returns:
            bool: Always ``False``.
        """
        self._text(self.QUESTION)
        self.console.line(LineKind.INFORMATION, self.UNCHANGED)
        self.logger.info("A free answer was given, and nothing was written.")
        return False

    def _ask(self, question: PlanQuestion, title: str) -> bool:
        """Show one question, read the answer and apply it.

        Args:
            question (PlanQuestion): The question.
            title (str): The title of the ticket.

        Returns:
            bool: ``True`` when the plan was written.
        """
        self.view.display(question)
        answer = PlanQuestionAnswer(self._choice(self.QUESTION, [option.value for option in question.options]))
        self.logger.debug("Chose the answer %s.", answer.value)
        match answer:
            case PlanQuestionAnswer.KEEP:
                return self._keep(question)
            case PlanQuestionAnswer.OTHER:
                return self._other()
            case _:
                return self._edit(question, answer, title)

    def _warn(self, questions: List[PlanQuestion]) -> None:
        """Print each question as a warning.

        Args:
            questions (List[PlanQuestion]): The questions.
        """
        for question in questions:
            self.view.display_warning(question)
        self.logger.info("Warned about %d questions.", len(questions))

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self) -> List[PlanQuestion]:
        """Find the questions the plan raises, but those kept before.

        Returns:
            List[PlanQuestion]: The questions, in order.
        """
        text = (self.folder / self.TICKET_FILE).read_text(encoding="utf-8")
        found = self.detection.questions(text, self.plan.tasks())
        events = self.progress.events()
        kept = [
            question
            for question in found
            if not any(event.startswith(self.KEPT_EVENT.format(key=question.key, reason="")) for event in events)
        ]
        self.logger.debug("%d of %d questions are left to ask.", len(kept), len(found))
        return kept

    def review(self, title: str) -> bool:
        """Show the questions, and ask them when there is a terminal and the plan is not approved.

        Args:
            title (str): The title of the ticket.

        Returns:
            bool: ``True`` only when ``PLAN.md`` was written again.
        """
        questions = self.questions()
        if not questions:
            self.logger.debug("The plan raises no question.")
            return False
        if not self.console.probe.is_interactive() or self.plan.approved():
            self._warn(questions)
            return False
        written = False
        for index, question in enumerate(questions):
            if question.key not in [item.key for item in self.questions()]:
                continue
            try:
                written = self._ask(question, title) or written
            except SETerminalNonInteractiveError:
                self.logger.warning("The input ended, so the questions left are warnings.")
                self._warn(questions[index:])
                return written
        return written
