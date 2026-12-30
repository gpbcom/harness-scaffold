from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.rule.lesson import RuleLessonCommand
from hscaffold.command.rule.pack import RulePackCommand
from hscaffold.module.rule.budget.budget import RuleBudget
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.draft.addition import RuleAddition
from hscaffold.module.rule.enforcer.registry.registry import RuleEnforcement
from hscaffold.module.rule.index.index import RuleIndexFile


class RuleCommand(LifecycleCommand):
    """Command class of ``hscaffold rule``, which holds no logic and calls the rules modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        NEW_HELP (str): Help of ``rule new``.
        ENFORCE_HELP (str): Help of ``rule enforce``.
        BUDGET_HELP (str): Help of ``rule budget``.
        CHECK_HELP (str): Help of ``rule check``.
        TITLE_HELP (str): Help of the title argument.
        STATEMENT_HELP (str): Help of the ``--statement`` option.
        WHY_HELP (str): Help of the ``--why`` option.
        CHECK_TEXT_HELP (str): Help of the ``--check`` option.
        NON_INTERACTIVE_HELP (str): Help of the ``--non-interactive`` option.
        ID_HELP (str): Help of the rule id argument.
        KIND_HELP (str): Help of the ``--kind`` option.
        PATH_HELP (str): Help of the ``--path`` option.
        WHAT_HELP (str): Help of the ``--what`` option.
        REMOVE_HELP (str): Help of the ``--remove`` option.
        ONLY_HELP (str): Help of the ``--only`` option.
        ADD_HELP (str): Help of ``rule add``.
        DRAFT_HELP (str): Help of the draft argument.
        YES_HELP (str): Help of the ``--yes`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "rule"
    HELP: ClassVar[str] = "Write the rules of the project, name their enforcers and check them."
    NEW_HELP: ClassVar[str] = "Write a rule with its page and its index entry."
    ENFORCE_HELP: ClassVar[str] = "Name, or remove, an enforcer of a rule."
    BUDGET_HELP: ClassVar[str] = "Measure what every session loads against its byte budget."
    CHECK_HELP: ClassVar[str] = (
        "Check that every rule has its page, its index entry and an enforcer, and the byte budget."
    )
    TITLE_HELP: ClassVar[str] = "Title of the new rule."
    STATEMENT_HELP: ClassVar[str] = "Statement of the rule."
    WHY_HELP: ClassVar[str] = "Why the rule exists."
    CHECK_TEXT_HELP: ClassVar[str] = "How the rule is checked."
    NON_INTERACTIVE_HELP: ClassVar[str] = "Never ask: refuse when a field is missing."
    ID_HELP: ClassVar[str] = "Id of the rule."
    KIND_HELP: ClassVar[str] = "Kind of the enforcer."
    PATH_HELP: ClassVar[str] = "Path of the enforcer."
    WHAT_HELP: ClassVar[str] = "What the enforcer does."
    REMOVE_HELP: ClassVar[str] = "Path of the enforcer to remove."
    ONLY_HELP: ClassVar[str] = "Check only this rule."
    ADD_HELP: ClassVar[str] = "Save a drafted rule once it proves itself and you approve it."
    DRAFT_HELP: ClassVar[str] = "YAML file of the drafted rule."
    YES_HELP: ClassVar[str] = "Save without asking. Only a person may pass it."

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
        """Give the method Typer runs for ``hscaffold rule``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def register(self, app: typer.Typer) -> None:
        """Add the ``rule`` group, with its five sub-commands and two sub-groups, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="new", help=self.NEW_HELP)(self.new)
        group.command(name="enforce", help=self.ENFORCE_HELP)(self.enforce)
        group.command(name="check", help=self.CHECK_HELP)(self.check)
        group.command(name="budget", help=self.BUDGET_HELP)(self.budget)
        group.command(name="add", help=self.ADD_HELP)(self.add)
        RulePackCommand().register(group)
        RuleLessonCommand().register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def new(
        self,
        ctx: typer.Context,
        title: Annotated[str, typer.Argument(help=RuleCommand.TITLE_HELP)],
        statement: Annotated[Optional[str], typer.Option("--statement", help=RuleCommand.STATEMENT_HELP)] = None,
        why: Annotated[Optional[str], typer.Option("--why", help=RuleCommand.WHY_HELP)] = None,
        check: Annotated[Optional[str], typer.Option("--check", help=RuleCommand.CHECK_TEXT_HELP)] = None,
        non_interactive: Annotated[
            bool, typer.Option("--non-interactive", help=RuleCommand.NON_INTERACTIVE_HELP)
        ] = False,
    ) -> None:
        """Write a rule with its page and its index entry.

        Args:
            ctx (typer.Context): Context of the invocation.
            title (str): Title of the rule.
            statement (Optional[str]): Statement, asked for when ``None``.
            why (Optional[str]): Reason, asked for when ``None``.
            check (Optional[str]): Check, asked for when ``None``.
            non_interactive (bool): Never ask.
        """
        self.logger.debug("Rule new, title %s, non-interactive %s.", title, non_interactive)
        code = RuleIndexFile(self._roots().project).create(title, statement, why, check, non_interactive)
        self._leave(ctx, code)

    def enforce(
        self,
        ctx: typer.Context,
        rule_id: Annotated[str, typer.Argument(metavar="ID", help=RuleCommand.ID_HELP)],
        kind: Annotated[Optional[str], typer.Option("--kind", help=RuleCommand.KIND_HELP)] = None,
        path: Annotated[Optional[str], typer.Option("--path", help=RuleCommand.PATH_HELP)] = None,
        what: Annotated[Optional[str], typer.Option("--what", help=RuleCommand.WHAT_HELP)] = None,
        remove: Annotated[Optional[str], typer.Option("--remove", help=RuleCommand.REMOVE_HELP)] = None,
    ) -> None:
        """Name, or remove, an enforcer of a rule.

        Args:
            ctx (typer.Context): Context of the invocation.
            rule_id (str): Id of the rule.
            kind (Optional[str]): Kind of the enforcer.
            path (Optional[str]): Path of the enforcer.
            what (Optional[str]): What the enforcer does.
            remove (Optional[str]): Enforcer to remove.
        """
        self.logger.debug("Rule enforce, id %s.", rule_id)
        code = RuleEnforcement(self._roots().project).enforce(rule_id, kind, path, what, remove)
        self._leave(ctx, code)

    def check(
        self,
        ctx: typer.Context,
        only: Annotated[Optional[str], typer.Option("--only", help=RuleCommand.ONLY_HELP)] = None,
    ) -> None:
        """Check the rules of the project.

        Args:
            ctx (typer.Context): Context of the invocation.
            only (Optional[str]): Id of the one rule to check, every rule when ``None``.
        """
        self.logger.debug("Rule check, only %s.", only)
        code = asyncio.run(RuleCheck(self._roots().project).check(only))
        self._leave(ctx, code)

    def budget(self, ctx: typer.Context) -> None:
        """Measure what every session loads against its byte budget.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Rule budget.")
        code = RuleBudget(self._roots().project).report()
        self._leave(ctx, code)

    def add(
        self,
        ctx: typer.Context,
        draft: Annotated[Path, typer.Argument(metavar="DRAFT", help=RuleCommand.DRAFT_HELP)],
        yes: Annotated[bool, typer.Option("--yes", help=RuleCommand.YES_HELP)] = False,
    ) -> None:
        """Save a drafted rule once it proves itself and the person approves it.

        Args:
            ctx (typer.Context): Context of the invocation.
            draft (Path): YAML file of the drafted rule.
            yes (bool): Save without asking.
        """
        self.logger.debug("Rule add, draft %s, yes %s.", draft, yes)
        code = asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))
        self._leave(ctx, code)
