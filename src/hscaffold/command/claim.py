from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.module.board.claim.claim import TicketClaim


class ClaimCommand(LifecycleCommand):
    """Command class of the ``hscaffold claim`` group, which holds no logic and calls the claim module.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        TAKE_OVER_HELP (str): Help of the ``--take-over`` option.
        TO_HELP (str): Help of the ``--to`` option.
        lookup (Optional[AdapterLookup]): Adapter lookup to use, ``None`` lets the module build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "claim"
    HELP: ClassVar[str] = "Claim tickets, hand them over, release them, or release the idle claims."
    TAKE_OVER_HELP: ClassVar[str] = "Take the ticket over from its holder, once the person confirms."
    TO_HELP: ClassVar[str] = "Handle of the person who receives the ticket."

    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            lookup (Optional[AdapterLookup]): Adapter lookup to use, kept as given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.lookup = lookup

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold claim take``.

        Returns:
            Callable[..., None]: The bound ``take`` method.
        """
        return self.take

    def register(self, app: typer.Typer) -> None:
        """Add the ``claim`` group to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="take", help="Claim tickets for yourself.")(self.take)
        group.command(name="handover", help="Hand a ticket you hold over to another person.")(self.handover)
        group.command(name="release", help="Release a ticket you hold.")(self.release)
        group.command(name="idle", help="Release the claims left idle for too long.")(self.idle)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def take(
        self,
        ctx: typer.Context,
        tickets: Annotated[List[str], typer.Argument(help="Tickets to claim, such as T2.04.")],
        take_over: Annotated[bool, typer.Option("--take-over", help=ClaimCommand.TAKE_OVER_HELP)] = False,
    ) -> None:
        """Claim tickets for the person.

        Args:
            ctx (typer.Context): Context of the invocation.
            tickets (List[str]): The tickets to claim.
            take_over (bool): Whether to take a held ticket over.
        """
        self.logger.debug("Claim %s, take over %s.", tickets, take_over)
        roots = self._roots()
        code = asyncio.run(TicketClaim(roots.project, roots.home, self.lookup).take(tickets, take_over))
        self._leave(ctx, code)

    def handover(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help="Ticket to hand over, such as T2.04.")],
        to: Annotated[str, typer.Option("--to", help=ClaimCommand.TO_HELP)],
    ) -> None:
        """Hand a ticket over to another person.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): The ticket to hand over.
            to (str): Handle of the person who receives it.
        """
        self.logger.debug("Hand %s over to %s.", ticket, to)
        roots = self._roots()
        code = asyncio.run(TicketClaim(roots.project, roots.home, self.lookup).hand_over(ticket, to))
        self._leave(ctx, code)

    def release(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help="Ticket to release, such as T2.04.")],
    ) -> None:
        """Release a ticket the person holds.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): The ticket to release.
        """
        self.logger.debug("Release %s.", ticket)
        roots = self._roots()
        code = asyncio.run(TicketClaim(roots.project, roots.home, self.lookup).release(ticket))
        self._leave(ctx, code)

    def idle(self, ctx: typer.Context) -> None:
        """Release the claims left idle for too long.

        Args:
            ctx (typer.Context): Context of the invocation.
        """
        self.logger.debug("Release the idle claims.")
        roots = self._roots()
        code = asyncio.run(TicketClaim(roots.project, roots.home, self.lookup).release_idle())
        self._leave(ctx, code)
