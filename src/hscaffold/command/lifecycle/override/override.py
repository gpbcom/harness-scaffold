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
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.module.lifecycle.override.propose.propose import OverrideProposer


class OverrideCommand(LifecycleCommand):
    """Command class of ``hscaffold override``, which holds no logic and calls the override proposer.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        PROPOSE_HELP (str): Help of ``override propose``.
        PATH_HELP (str): Help of the path argument.
        TO_HELP (str): Help of the ``--to`` option.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "override"
    HELP: ClassVar[str] = "Work with the overrides of the harness."
    PROPOSE_HELP: ClassVar[str] = "Propose an override to the project, the company configuration or the engine."
    PATH_HELP: ClassVar[str] = "The override file, in the project or your personal overrides folder."
    TO_HELP: ClassVar[str] = "The level to propose the override to."
    DRY_RUN_HELP: ClassVar[str] = "Show the proposal and push nothing."
    YES_HELP: ClassVar[str] = "Confirm the proposal yourself, without being asked."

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
        """Give the method Typer runs for ``hscaffold override propose``.

        Returns:
            Callable[..., None]: The bound ``propose`` method.
        """
        return self.propose

    def register(self, app: typer.Typer) -> None:
        """Add the ``override`` group, with its ``propose`` command, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="propose", help=self.PROPOSE_HELP)(self.propose)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def propose(
        self,
        ctx: typer.Context,
        path: Annotated[Path, typer.Argument(help=OverrideCommand.PATH_HELP)],
        to: Annotated[OverrideLevel, typer.Option("--to", help=OverrideCommand.TO_HELP)],
        dry_run: Annotated[bool, typer.Option("--dry-run", help=OverrideCommand.DRY_RUN_HELP)] = False,
        yes: Annotated[bool, typer.Option("--yes", help=OverrideCommand.YES_HELP)] = False,
    ) -> None:
        """Propose one override to a level above it.

        Args:
            ctx (typer.Context): Context of the invocation.
            path (Path): The override.
            to (OverrideLevel): The level it is proposed to.
            dry_run (bool): Whether to only show the proposal.
            yes (bool): Whether the person already confirms it.
        """
        self.logger.debug("Override propose to %s, dry run %s, yes %s.", to, dry_run, yes)
        code = asyncio.run(OverrideProposer(self._roots().project).propose(path, to, dry_run, yes))
        self._leave(ctx, code)
