from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.group.run.factory.factory import TicketGroupRunFactory
from hscaffold.module.ticket.opening.opening import TicketOpening


class TicketCommand(LifecycleCommand):
    """Command class of ``hscaffold ticket``, which holds no logic and calls the ticket modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        OPEN_HELP (str): Help of ``ticket open``.
        PLAN_HELP (str): Help of ``ticket plan``.
        APPROVE_HELP (str): Help of ``ticket approve``.
        RUN_HELP (str): Help of ``ticket run``.
        ID_HELP (str): Help of the ticket id argument.
        REFS_HELP (str): Help of the references argument.
        WORKFLOW_HELP (str): Help of the ``--workflow`` option of ``ticket plan``.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "ticket"
    HELP: ClassVar[str] = "Open a ticket of the roadmap, plan it and run its approved plan."
    OPEN_HELP: ClassVar[str] = "Write the TICKET.md of a ticket of the roadmap."
    PLAN_HELP: ClassVar[str] = "Write the PLAN.md of a ticket as a task graph, awaiting approval."
    APPROVE_HELP: ClassVar[str] = "Approve the plans of a group of tickets after one question, so that they can run."
    RUN_HELP: ClassVar[str] = "Run the approved plan of a ticket wave by wave and leave its files uncommitted."
    ID_HELP: ClassVar[str] = "Id of the ticket, such as T1.01."
    REFS_HELP: ClassVar[str] = "References of the group: tickets, epics or phases, such as T2.04 E2.1 P2."
    WORKFLOW_HELP: ClassVar[str] = (
        "Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given."
    )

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
        """Add the ``ticket`` group, with its four sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="open", help=self.OPEN_HELP)(self.open_ticket)
        group.command(name="plan", help=self.PLAN_HELP)(self.plan_ticket)
        group.command(name="approve", help=self.APPROVE_HELP)(self.approve_tickets)
        group.command(name="run", help=self.RUN_HELP)(self.run_ticket)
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
    ) -> None:
        """Run the approved plans of a group of tickets and leave their files uncommitted.

        Args:
            ctx (typer.Context): Context of the invocation.
            refs (List[str]): References of the group.
        """
        self.logger.debug("Ticket run, %d references.", len(refs))
        run = TicketGroupRunFactory(self._roots().project, refs).create()
        asyncio.run(run.execute())
        self._leave(ctx, run.exit_code)
