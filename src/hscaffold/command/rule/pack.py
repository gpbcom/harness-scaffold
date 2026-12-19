from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.rule.pack.install.install import RulePackInstall
from hscaffold.module.rule.pack.removal.removal import RulePackRemoval


class RulePackCommand(LifecycleCommand):
    """Command class of ``hscaffold rule pack``, which holds no logic and calls the rule pack modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        ADD_HELP (str): Help of ``rule pack add``.
        OFF_HELP (str): Help of ``rule pack off``.
        UPDATE_HELP (str): Help of ``rule pack update``.
        REMOVE_HELP (str): Help of ``rule pack remove``.
        SOURCE_HELP (str): Help of the source argument.
        RULE_HELP (str): Help of the rule argument.
        PACK_NAME_HELP (str): Help of the pack name argument.
        VERSION_HELP (str): Help of the ``--version`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        REASON_HELP (str): Help of the ``--reason`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str] = "Choose the rule packs of the project: add, turn a rule off, update and remove."
    ADD_HELP: ClassVar[str] = "Add a rule pack from a source, after a preview."
    OFF_HELP: ClassVar[str] = "Turn one rule of a pack off, with its reason."
    UPDATE_HELP: ClassVar[str] = "Update an installed rule pack, after a preview."
    REMOVE_HELP: ClassVar[str] = "Remove an installed rule pack."
    SOURCE_HELP: ClassVar[str] = "Source of the pack: a path, a git URL or a registry name."
    RULE_HELP: ClassVar[str] = "Id of the rule to turn off."
    PACK_NAME_HELP: ClassVar[str] = "Name of the installed pack."
    VERSION_HELP: ClassVar[str] = "Version of the pack."
    YES_HELP: ClassVar[str] = "Apply without asking. Only a person may pass it."
    REASON_HELP: ClassVar[str] = "Why the rule is turned off."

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
        """Give the method Typer runs for ``hscaffold rule pack``.

        Returns:
            Callable[..., None]: The bound ``add`` method.
        """
        return self.add

    def register(self, app: typer.Typer) -> None:
        """Add the ``pack`` group, with its four commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="add", help=self.ADD_HELP)(self.add)
        group.command(name="off", help=self.OFF_HELP)(self.off)
        group.command(name="update", help=self.UPDATE_HELP)(self.update)
        group.command(name="remove", help=self.REMOVE_HELP)(self.remove)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def add(
        self,
        ctx: typer.Context,
        source: Annotated[str, typer.Argument(metavar="SOURCE", help=RulePackCommand.SOURCE_HELP)],
        version: Annotated[Optional[str], typer.Option("--version", help=RulePackCommand.VERSION_HELP)] = None,
        yes: Annotated[bool, typer.Option("--yes", help=RulePackCommand.YES_HELP)] = False,
    ) -> None:
        """Add a rule pack from a source.

        Args:
            ctx (typer.Context): Context of the invocation.
            source (str): Source of the pack.
            version (Optional[str]): Version to install, the latest when ``None``.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Rule pack add, yes %s.", yes)
        code = asyncio.run(RulePackInstall(self._roots().project).add(source, version, yes))
        self._leave(ctx, code)

    def off(
        self,
        ctx: typer.Context,
        rule: Annotated[str, typer.Argument(metavar="RULE", help=RulePackCommand.RULE_HELP)],
        reason: Annotated[Optional[str], typer.Option("--reason", help=RulePackCommand.REASON_HELP)] = None,
    ) -> None:
        """Turn one rule of a pack off.

        Args:
            ctx (typer.Context): Context of the invocation.
            rule (str): Id of the rule.
            reason (Optional[str]): Why the rule is turned off.
        """
        self.logger.debug("Rule pack off, rule %s.", rule)
        code = RulePackRemoval(self._roots().project).off(rule, reason)
        self._leave(ctx, code)

    def update(
        self,
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(metavar="NAME", help=RulePackCommand.PACK_NAME_HELP)],
        version: Annotated[Optional[str], typer.Option("--version", help=RulePackCommand.VERSION_HELP)] = None,
        yes: Annotated[bool, typer.Option("--yes", help=RulePackCommand.YES_HELP)] = False,
    ) -> None:
        """Update an installed rule pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (str): Name of the pack.
            version (Optional[str]): Version to install, the latest when ``None``.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Rule pack update, name %s, yes %s.", name, yes)
        code = asyncio.run(RulePackInstall(self._roots().project).update(name, version, yes))
        self._leave(ctx, code)

    def remove(
        self,
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(metavar="NAME", help=RulePackCommand.PACK_NAME_HELP)],
        yes: Annotated[bool, typer.Option("--yes", help=RulePackCommand.YES_HELP)] = False,
    ) -> None:
        """Remove an installed rule pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (str): Name of the pack.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Rule pack remove, name %s, yes %s.", name, yes)
        code = RulePackRemoval(self._roots().project).remove(name, yes)
        self._leave(ctx, code)
