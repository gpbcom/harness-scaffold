from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.spec.change.archive.archive import SpecChangeArchive
from hscaffold.module.spec.change.check.check import SpecChangeCheck
from hscaffold.module.spec.change.creation.creation import SpecChangeCreation
from hscaffold.module.spec.change.merge.merge import SpecChangeMerge


class SpecChangeCommand(LifecycleCommand):
    """Command class of ``hscaffold spec change``, which holds no logic and calls the change modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        NEW_HELP (str): Help of ``spec change new``.
        CHECK_HELP (str): Help of ``spec change check``.
        MERGE_HELP (str): Help of ``spec change merge``.
        ARCHIVE_HELP (str): Help of ``spec change archive``.
        TICKET_HELP (str): Help of the ``ticket`` argument.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "change"
    HELP: ClassVar[str] = (
        "Propose, check, merge and archive a change to the specifications as a delta. "  # noqa: E501
        "It works only when specs.change-format is delta."
    )
    NEW_HELP: ClassVar[str] = "Create the change folder of a ticket, with its proposal."
    CHECK_HELP: ClassVar[str] = "Check the proposal of a ticket against the living pages."
    MERGE_HELP: ClassVar[str] = "Merge the proposal of a ticket into the living pages."
    ARCHIVE_HELP: ClassVar[str] = "Archive the merged proposal of a ticket."
    TICKET_HELP: ClassVar[str] = "ID of the ticket, such as T2.13."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    YES_HELP: ClassVar[str] = "Merge without asking."
    DRY_RUN_HELP: ClassVar[str] = "Show what the merge would write and write nothing."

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
        """Give the method Typer runs for ``hscaffold spec change``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def register(self, app: typer.Typer) -> None:
        """Add the ``change`` group, with its four sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="new", help=self.NEW_HELP)(self.new)
        group.command(name="check", help=self.CHECK_HELP)(self.check)
        group.command(name="merge", help=self.MERGE_HELP)(self.merge)
        group.command(name="archive", help=self.ARCHIVE_HELP)(self.archive)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def new(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)],
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecChangeCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Create the change folder of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): ID of the ticket.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec change new <ticket> [--folder <path>]``.
            - Exit codes: 0 when done or when there is nothing to do.
            - Exit code 1 when ``specs.change-format`` is not ``delta`` or a write failed.
            - Exit code 2 for a missing argument, a malformed ticket or no usable ``harness.yaml``.
        """
        self.logger.debug("Spec change new, ticket %s, folder %s.", ticket, folder)
        code = SpecChangeCreation(self._roots(), folder).new(ticket)
        self._leave(ctx, code)

    def check(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)],
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecChangeCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Check the proposal of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): ID of the ticket.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec change check <ticket> [--folder <path>]``.
            - Exit codes: 0 when the proposal has no finding.
            - Exit code 1 when ``specs.change-format`` is not ``delta`` or for a problem or a finding.
            - Exit code 2 for a missing argument, a malformed ticket, a missing proposal or no usable
              ``harness.yaml``.
        """
        self.logger.debug("Spec change check, ticket %s, folder %s.", ticket, folder)
        code = SpecChangeCheck(self._roots(), folder).check(ticket)
        self._leave(ctx, code)

    def merge(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)],
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecChangeCommand.FOLDER_HELP)] = None,
        assume_yes: Annotated[bool, typer.Option("--yes", help=SpecChangeCommand.YES_HELP)] = False,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=SpecChangeCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Merge the proposal of a ticket into the living pages.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): ID of the ticket.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
            assume_yes (bool): Whether to merge without asking.
            dry_run (bool): Whether to write nothing.

        Notes:
            - Usage: ``hscaffold spec change merge <ticket> [--folder <path>] [--yes] [--dry-run]``.
            - Exit codes: 0 when done, with nothing to do, after a dry run or when the merge is declined.
            - Exit code 1 when ``specs.change-format`` is not ``delta``, for a problem, a changed living page,
              nobody to confirm or a failed write.
            - Exit code 2 for a missing argument, a malformed ticket, a missing proposal or no usable
              ``harness.yaml``.
        """
        self.logger.debug(
            "Spec change merge, ticket %s, folder %s, yes %s, dry run %s.", ticket, folder, assume_yes, dry_run
        )
        code = SpecChangeMerge(self._roots(), folder, assume_yes, dry_run).merge(ticket)
        self._leave(ctx, code)

    def archive(
        self,
        ctx: typer.Context,
        ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)],
    ) -> None:
        """Archive the merged proposal of a ticket.

        Args:
            ctx (typer.Context): Context of the invocation.
            ticket (str): ID of the ticket.

        Notes:
            - Usage: ``hscaffold spec change archive <ticket>``.
            - Exit codes: 0 when done or when there is nothing to do.
            - Exit code 1 when ``specs.change-format`` is not ``delta`` or a write failed.
            - Exit code 2 for a missing argument, a malformed ticket, a missing proposal or no usable
              ``harness.yaml``.
        """
        self.logger.debug("Spec change archive, ticket %s.", ticket)
        code = SpecChangeArchive(self._roots()).archive(ticket)
        self._leave(ctx, code)
