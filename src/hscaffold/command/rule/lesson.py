from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.rule.lesson.lesson import LessonLog


class RuleLessonCommand(LifecycleCommand):
    """Command class of ``hscaffold rule lesson``, which holds no logic and calls the lesson log.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        ADD_HELP (str): Help of ``rule lesson add``.
        UPDATE_HELP (str): Help of ``rule lesson update``.
        LIST_HELP (str): Help of ``rule lesson list``.
        TITLE_HELP (str): Help of the title argument.
        SEEN_HELP (str): Help of the ``--seen`` option.
        WHAT_HELP (str): Help of the ``--what`` option.
        CAUSE_HELP (str): Help of the ``--cause`` option.
        ID_HELP (str): Help of the lesson id argument.
        STATUS_HELP (str): Help of the ``--status`` option.
        FIX_HELP (str): Help of the ``--fix`` option.
        TEST_HELP (str): Help of the ``--test`` option.
        RULE_HELP (str): Help of the ``--rule`` option.
        OPEN_HELP (str): Help of the ``--open`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "lesson"
    HELP: ClassVar[str] = "Record the lessons of the harness and close them with their proof."
    ADD_HELP: ClassVar[str] = "Record a lesson of the harness the day it is met."
    UPDATE_HELP: ClassVar[str] = "Change a lesson, closing it only with its fix, its test and the rule that lists it."
    LIST_HELP: ClassVar[str] = "List the lessons, or only those not closed."
    TITLE_HELP: ClassVar[str] = "One-line title of the lesson."
    SEEN_HELP: ClassVar[str] = "Where the gap was seen."
    WHAT_HELP: ClassVar[str] = "What happened."
    CAUSE_HELP: ClassVar[str] = "Why it happened."
    ID_HELP: ClassVar[str] = "Id of the lesson, such as L-01."
    STATUS_HELP: ClassVar[str] = "New status of the lesson."
    FIX_HELP: ClassVar[str] = "How the gap was fixed."
    TEST_HELP: ClassVar[str] = "Test that fails without the fix. Repeat it for several, they replace the old ones."
    RULE_HELP: ClassVar[str] = "Id of a rule that lists the test. Repeat it for several, they replace the old ones."
    OPEN_HELP: ClassVar[str] = "List only the lessons that are not closed."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold rule lesson``.

        Returns:
            Callable[..., None]: The bound ``show`` method.
        """
        return self.show

    def register(self, app: typer.Typer) -> None:
        """Add the ``lesson`` group, with its three commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="add", help=self.ADD_HELP)(self.add)
        group.command(name="update", help=self.UPDATE_HELP)(self.update)
        group.command(name="list", help=self.LIST_HELP)(self.show)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def add(
        self,
        ctx: typer.Context,
        title: Annotated[str, typer.Argument(metavar="TITLE", help=RuleLessonCommand.TITLE_HELP)],
        seen: Annotated[Optional[str], typer.Option("--seen", help=RuleLessonCommand.SEEN_HELP)] = None,
        what: Annotated[Optional[str], typer.Option("--what", help=RuleLessonCommand.WHAT_HELP)] = None,
        cause: Annotated[Optional[str], typer.Option("--cause", help=RuleLessonCommand.CAUSE_HELP)] = None,
    ) -> None:
        """Record a new lesson.

        Args:
            ctx (typer.Context): Context of the invocation.
            title (str): Title of the lesson.
            seen (Optional[str]): Where the gap was seen.
            what (Optional[str]): What happened.
            cause (Optional[str]): Why it happened.
        """
        self.logger.debug("Rule lesson add.")
        code = LessonLog(self._roots().project).add(title, seen, what, cause)
        self._leave(ctx, code)

    def update(
        self,
        ctx: typer.Context,
        lesson_id: Annotated[str, typer.Argument(metavar="ID", help=RuleLessonCommand.ID_HELP)],
        status: Annotated[Optional[LessonStatus], typer.Option("--status", help=RuleLessonCommand.STATUS_HELP)] = None,
        fix: Annotated[Optional[str], typer.Option("--fix", help=RuleLessonCommand.FIX_HELP)] = None,
        test: Annotated[Optional[List[str]], typer.Option("--test", help=RuleLessonCommand.TEST_HELP)] = None,
        rule: Annotated[Optional[List[str]], typer.Option("--rule", help=RuleLessonCommand.RULE_HELP)] = None,
    ) -> None:
        """Change a lesson.

        Args:
            ctx (typer.Context): Context of the invocation.
            lesson_id (str): Id of the lesson.
            status (Optional[LessonStatus]): New status, kept when ``None``.
            fix (Optional[str]): New fix, kept when ``None``.
            test (Optional[List[str]]): Tests that replace the old ones, kept when ``None``.
            rule (Optional[List[str]]): Rules that replace the old ones, kept when ``None``.
        """
        self.logger.debug("Rule lesson update.")
        code = LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule)
        self._leave(ctx, code)

    def show(
        self,
        ctx: typer.Context,
        open_only: Annotated[bool, typer.Option("--open", help=RuleLessonCommand.OPEN_HELP)] = False,
    ) -> None:
        """List the lessons.

        Args:
            ctx (typer.Context): Context of the invocation.
            open_only (bool): Whether to leave out the closed lessons.
        """
        self.logger.debug("Rule lesson list, open only %s.", open_only)
        code = LessonLog(self._roots().project).show(open_only)
        self._leave(ctx, code)
