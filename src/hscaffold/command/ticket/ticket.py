from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.rule.hook.git.flow.flow import GitHookFlow
from hscaffold.module.ticket.finish.fixup.factory.factory import TicketFixupFactory
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.group.run.factory.factory import TicketGroupRunFactory
from hscaffold.module.ticket.opening.opening import TicketOpening
from hscaffold.module.ticket.progress.status.status import TicketStatus
from hscaffold.module.ticket.push.diff.diff import TicketDiff
from hscaffold.module.ticket.timing.review.review import TicketReviewTimer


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
        TICKET_REFS_HELP (str): Help of the ticket ids argument of ``ticket status``.
        WORKFLOW_HELP (str): Help of the ``--workflow`` option of ``ticket plan``.
        SUBJECT_HELP (str): Help of the ``--subject`` option of ``ticket fixup``.
        PATHS_HELP (str): Help of the paths argument of ``ticket fixup``.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option of ``ticket fixup``.
        FORCE_HELP (str): Help of the ``--force`` option of ``ticket run``.
        NO_PILOTS_HELP (str): Help of the ``--no-pilots`` option of ``ticket run``.
        REVIEW_HELP (str): Help of ``ticket review``.
        STATUS_HELP (str): Help of ``ticket status``.
        SETUP_HELP (str): Help of ``ticket setup``.
        START_HELP (str): Help of the ``--start`` option of ``ticket review``.
        END_HELP (str): Help of the ``--end`` option of ``ticket review``.
        WATCH_HELP (str): Help of the ``--watch`` option of ``ticket status``.
        STOPPED_HELP (str): Help of the ``--stopped`` option of ``ticket status``.
        RUN_OPTION_HELP (str): Help of the ``--run`` option of ``ticket status``.
        REASON_HELP (str): Help of the ``--reason`` option of ``ticket status``.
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
    TICKET_REFS_HELP: ClassVar[str] = (
        "Ids of the tickets, such as T2.04, every ticket with a journal when none is given."
    )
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
    REVIEW_HELP: ClassVar[str] = "Time the person's code review of a ticket, with --start then --end."
    STATUS_HELP: ClassVar[str] = "Print the progress report of the runs once, or watch them until they end."
    SETUP_HELP: ClassVar[str] = "Turn on the Git hooks of this clone."
    START_HELP: ClassVar[str] = "Start the review timer."
    END_HELP: ClassVar[str] = "Stop the review timer and write the review time in PROGRESS.md."
    WATCH_HELP: ClassVar[str] = (
        "Print the report every interval until every run has ended, been stopped or been merged."
    )
    STOPPED_HELP: ClassVar[str] = "Record that the run given by --run was stopped by hand."
    RUN_OPTION_HELP: ClassVar[str] = "Id of the ticket whose run was stopped by hand."
    REASON_HELP: ClassVar[str] = "Why the run was stopped by hand."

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
        """Add the ``ticket`` group, with its nine sub-commands, to a Typer application.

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
        group.command(name="review", help=self.REVIEW_HELP)(self.review_ticket)
        group.command(name="status", help=self.STATUS_HELP)(self.status_tickets)
        group.command(name="setup", help=self.SETUP_HELP)(self.setup_clone)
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

    def review_ticket(
        self,
        ctx: typer.Context,
        ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)],
        start: Annotated[bool, typer.Option("--start", help=TicketCommand.START_HELP)] = False,
        end: Annotated[bool, typer.Option("--end", help=TicketCommand.END_HELP)] = False,
    ) -> None:
        """Start or end the timer of the code review of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket_id (str): Id of the ticket.
            start (bool): Whether to start the review.
            end (bool): Whether to end the review.
        """
        self.logger.debug("Ticket review, id %s, start %s, end %s.", ticket_id, start, end)
        code = asyncio.run(TicketReviewTimer(self._roots().project).time(ticket_id, start, end))
        self._leave(ctx, code)

    def status_tickets(
        self,
        ctx: typer.Context,
        refs: Annotated[
            Optional[List[str]], typer.Argument(metavar="REFS", help=TicketCommand.TICKET_REFS_HELP)
        ] = None,
        watch: Annotated[bool, typer.Option("--watch", help=TicketCommand.WATCH_HELP)] = False,
        stopped: Annotated[bool, typer.Option("--stopped", help=TicketCommand.STOPPED_HELP)] = False,
        run: Annotated[Optional[str], typer.Option("--run", help=TicketCommand.RUN_OPTION_HELP)] = None,
        reason: Annotated[Optional[str], typer.Option("--reason", help=TicketCommand.REASON_HELP)] = None,
    ) -> None:
        """Print or watch the progress of the runs, or record a run stopped by hand.

        Args:
            ctx (typer.Context): Context of the invocation.
            refs (Optional[List[str]]): Ids of the tickets, ``None`` for every ticket with a journal.
            watch (bool): Whether to follow the runs until they end.
            stopped (bool): Whether the person stopped the run of ``run`` by hand.
            run (Optional[str]): Id of the ticket stopped by hand, ``None`` when not given.
            reason (Optional[str]): Why the run was stopped, ``None`` when not given.
        """
        self.logger.debug("Ticket status, watch %s, stopped %s.", watch, stopped)
        code = asyncio.run(TicketStatus(self._roots().project).status(refs, watch, stopped, run, reason))
        self._leave(ctx, code)

    def setup_clone(self, ctx: typer.Context) -> None:
        """Turn on the Git hooks of the clone.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Ticket setup.")
        self._leave(ctx, GitHookFlow().setup())
