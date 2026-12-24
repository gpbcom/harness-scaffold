from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.board.activity.activity import TeamActivityView


class ShowCommand(LifecycleCommand):
    """Command class of ``hscaffold board`` with no sub-command, which holds no logic and calls the team activity view.

    Attributes:
        NAME (str): Name of the command group it shows the board of.
        HELP (str): Help of the group callback.
        SYNC_HELP (str): Help of the ``--sync`` option.
        PLAIN_HELP (str): Help of the ``--plain`` option.
        PHASE_HELP (str): Help of the ``--phase`` option.
        JSON_HELP (str): Help of the ``--json`` option.
        TEAM_HELP (str): Help of the ``--team`` option.
        PERSON_HELP (str): Help of the ``--person`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "board"
    HELP: ClassVar[str] = "Show the board: per phase, each ticket under its column, with its worktree and pull request."
    SYNC_HELP: ClassVar[str] = (
        "Recompute the columns from the project-management tool first, and refresh the local cache."
    )
    PLAIN_HELP: ClassVar[str] = "Print plain text, with no colour, icon or box drawing."
    PHASE_HELP: ClassVar[str] = "Show only this phase, such as P6."
    JSON_HELP: ClassVar[str] = "Print the board as JSON for a script."
    TEAM_HELP: ClassVar[str] = (
        "Show who works on what: each person, their claims, pull requests and the approvals waiting."
    )
    PERSON_HELP: ClassVar[str] = "Show only this person of team.people, such as ana. Implies --team."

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
        """Give the method Typer runs for ``hscaffold board``.

        Returns:
            Callable[..., None]: The bound ``show`` method.
        """
        return self.show

    def register(self, app: typer.Typer) -> None:
        """Make ``show`` the callback of the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.callback(invoke_without_command=True, help=self.HELP)(self.show)
        self.logger.debug("Registered the callback of the %s group.", self.NAME)

    def show(
        self,
        ctx: typer.Context,
        sync: Annotated[bool, typer.Option("--sync", help=ShowCommand.SYNC_HELP)] = False,
        plain: Annotated[bool, typer.Option("--plain", help=ShowCommand.PLAIN_HELP)] = False,
        phase: Annotated[Optional[str], typer.Option("--phase", help=ShowCommand.PHASE_HELP)] = None,
        as_json: Annotated[bool, typer.Option("--json", help=ShowCommand.JSON_HELP)] = False,
        team: Annotated[bool, typer.Option("--team", help=ShowCommand.TEAM_HELP)] = False,
        person: Annotated[Optional[str], typer.Option("--person", help=ShowCommand.PERSON_HELP)] = None,
    ) -> None:
        """Show the board or who works on what, unless a sub-command is invoked.

        Args:
            ctx (typer.Context): Context of the invocation.
            sync (bool): Whether the board tool is read first.
            plain (bool): Whether plain output is asked for.
            phase (Optional[str]): The only phase to show, every phase when ``None``.
            as_json (bool): Whether the board is printed as JSON.
            team (bool): Whether the team screen is asked for.
            person (Optional[str]): The only person to show, which asks for the team screen too, everyone when ``None``.
        """
        self.logger.debug(
            "Board, sync %s, plain %s, phase %s, JSON %s, team %s, person %s.",
            sync,
            plain,
            phase,
            as_json,
            team,
            person,
        )
        TeamActivityView(self._roots().project, plain).entry(
            ctx.invoked_subcommand, ctx.exit, sync, phase, as_json, team, person
        )
