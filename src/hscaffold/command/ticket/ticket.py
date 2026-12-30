from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.ticket.finish.fixup.factory.factory import TicketFixupFactory
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.group.run.factory.factory import TicketGroupRunFactory
from hscaffold.module.ticket.opening.opening import TicketOpening
from hscaffold.module.ticket.push.diff.diff import TicketDiff


class TicketCommand(LifecycleCommand):
    """Command class of ``hscaffold ticket``, which holds no logic and calls the ticket modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        OPEN_HELP (str): Help of ``ticket open``.
        PLAN_HELP (str): Help of ``ticket plan``.
        APPROVE_HELP (str): Help of ``ticket approve``.
        RUN_HELP (str): Help of ``ticket run``.
        FIXUP_HELP (str): Help of ``ticket fixup``.
        DIFF_HELP (str): Help of ``ticket diff``.
        ID_HELP (str): Help of the ticket id argument.
        REFS_HELP (str): Help of the references argument.
        WORKFLOW_HELP (str): Help of the ``--workflow`` option of ``ticket plan``.
        SUBJECT_HELP (str): Help of the ``--subject`` option of ``ticket fixup``.
        PATHS_HELP (str): Help of the paths argument of ``ticket fixup``.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option of ``ticket fixup``.
        FORCE_HELP (str): Help of the ``--force`` option of ``ticket run``.
        NO_PILOTS_HELP (str): Help of the ``--no-pilots`` option of ``ticket run``.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "ticket"
    HELP: ClassVar[str] = "Open a ticket of the roadmap, plan it and run its approved plan."
    OPEN_HELP: ClassVar[str] = "Write the TICKET.md of a ticket of the roadmap."
    PLAN_HELP: ClassVar[str] = "Write the PLAN.md of a ticket as a task graph, awaiting approval."
    APPROVE_HELP: ClassVar[str] = "Approve the plans of a group of tickets after one question, so that they can run."
    RUN_HELP: ClassVar[str] = "Run the approved plan of a ticket wave by wave and leave its files uncommitted."
    FIXUP_HELP: ClassVar[str] = "Commit a fix of a finished ticket and push it to its open pull request."
    DIFF_HELP: ClassVar[str] = "Print the diff of the files of a ticket, to review before approving its push."
    ID_HELP: ClassVar[str] = "Id of the ticket, such as T1.01."
    REFS_HELP: ClassVar[str] = "References of the group: tickets, epics or phases, such as T2.04 E2.1 P2."
    WORKFLOW_HELP: ClassVar[str] = (
        "Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given."
    )
    SUBJECT_HELP: ClassVar[str] = "What the fix-up fixes, written in the subject of its commit."
    PATHS_HELP: ClassVar[str] = "Paths to commit, relative to the root of the project."
    DRY_RUN_HELP: ClassVar[str] = "Show what would be done, without committing or pushing anything."
    FORCE_HELP: ClassVar[str] = (
        "Start the held tickets on your word, the problems logged in their PROGRESS.md, "
        "never a done ticket or one you are not the verified assignee of."
    )
    NO_PILOTS_HELP: ClassVar[str] = "Start the largest set of tickets at once, with no pilot ticket first."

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
        """Give the method Typer runs for ``hscaffold ticket``.

        Returns:
            Callable[..., None]: The bound ``plan_ticket`` method.
        """
        return self.plan_ticket

    def register(self, app: typer.Typer) -> None:
        """Add the ``ticket`` group, with its six sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="open", help=self.OPEN_HELP)(self.open_ticket)
        group.command(name="plan", help=self.PLAN_HELP)(self.plan_ticket)
        group.command(name="approve", help=self.APPROVE_HELP)(self.approve_tickets)
        group.command(name="run", help=self.RUN_HELP)(self.run_ticket)
        group.command(name="fixup", help=self.FIXUP_HELP)(self.fixup_ticket)
        group.command(name="diff", help=self.DIFF_HELP)(self.diff_ticket)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def open_ticket(
        self,
        ctx: typer.Context,
        ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)],
    ) -> None:
        """Write the ``TICKET.md`` of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket_id (str): Id of the ticket.
        """
        self.logger.debug("Ticket open, id %s.", ticket_id)
        code = asyncio.run(TicketOpening(self._roots().project).open_ticket(ticket_id))
        self._leave(ctx, code)

    def plan_ticket(
        self,
        ctx: typer.Context,
        refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)],
        workflow: Annotated[Optional[str], typer.Option("--workflow", help=TicketCommand.WORKFLOW_HELP)] = None,
    ) -> None:
        """Write the ``PLAN.md`` of each ticket of a group.

        Args:
            ctx (typer.Context): Context of the invocation.
            refs (List[str]): References of the group.
            workflow (Optional[str]): Workflow pack to plan with, ``None`` when not given.
        """
        self.logger.debug("Ticket plan, %d references.", len(refs))
        code = asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow))
        self._leave(ctx, code)

    def approve_tickets(
        self,
        ctx: typer.Context,
        refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)],
    ) -> None:
        """Approve the plans of a group of tickets.

        Args:
            ctx (typer.Context): Context of the invocation.
            refs (List[str]): References of the group.
        """
        self.logger.debug("Ticket approve, %d references.", len(refs))
        code = asyncio.run(TicketGroupApproval(self._roots().project).approve(refs))
        self._leave(ctx, code)

    def run_ticket(
        self,
        ctx: typer.Context,
        refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)],
        force: Annotated[bool, typer.Option("--force", help=TicketCommand.FORCE_HELP)] = False,
        no_pilots: Annotated[bool, typer.Option("--no-pilots", help=TicketCommand.NO_PILOTS_HELP)] = False,
    ) -> None:
        """Run the approved plans of a group of tickets and leave their files uncommitted.

        Args:
            ctx (typer.Context): Context of the invocation.
            refs (List[str]): References of the group.
            force (bool): Whether a held ticket starts on the person's word.
            no_pilots (bool): Whether no pilot ticket starts first.
        """
        self.logger.debug("Ticket run, %d references, force %s, no pilots %s.", len(refs), force, no_pilots)
        run = TicketGroupRunFactory(self._roots().project, refs, force=force, pilots=not no_pilots).create()
        asyncio.run(run.execute())
        self._leave(ctx, run.exit_code)

    def fixup_ticket(
        self,
        ctx: typer.Context,
        ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)],
        paths: Annotated[List[str], typer.Argument(metavar="PATHS", help=TicketCommand.PATHS_HELP)],
        subject: Annotated[str, typer.Option("--subject", help=TicketCommand.SUBJECT_HELP)],
        dry_run: Annotated[bool, typer.Option("--dry-run", help=TicketCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Commit a fix of a finished ticket on its open pull request.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket_id (str): Id of the ticket.
            paths (List[str]): Paths to commit.
            subject (str): What the fix-up fixes.
            dry_run (bool): Whether nothing is committed nor pushed.
        """
        self.logger.debug("Ticket fixup, id %s, %d paths.", ticket_id, len(paths))
        fixup = TicketFixupFactory(self._roots().project, ticket_id, subject, paths, dry_run).create()
        asyncio.run(fixup.execute())
        self._leave(ctx, fixup.exit_code)

    def diff_ticket(
        self,
        ctx: typer.Context,
        ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)],
    ) -> None:
        """Print the diff of the files of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket_id (str): Id of the ticket.
        """
        self.logger.debug("Ticket diff, id %s.", ticket_id)
        code = asyncio.run(TicketDiff(self._roots().project).show(ticket_id))
        self._leave(ctx, code)
