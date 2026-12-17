from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.spec.page.creation import SpecPageCreation


class SpecNewCommand(LifecycleCommand):
    """Command class of ``hscaffold spec new``, which holds no logic and calls the page creation module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        KIND_HELP (str): Help of the ``kind`` argument.
        OWNER_HELP (str): Help of the ``--owner`` option.
        TITLE_HELP (str): Help of the ``--title`` option.
        BATCH_HELP (str): Help of the ``--batch`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>]
          [--folder <path>]``, which prints ``<ID> <path>`` per page.
        - Exit codes: 0 on success.
        - Exit code 2 for an unknown kind, a malformed owner or an owner with no folder, a missing title
          or a bad batch file.
        - Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.
    """

    NAME: ClassVar[str] = "new"
    HELP: ClassVar[str] = "Create a specification page with its next free ID."
    KIND_HELP: ClassVar[str] = "Kind of the page: uc, fl, br, e, s, req, i, d or q."
    OWNER_HELP: ClassVar[str] = "Capability that owns the page, F<n> or T<nn>, none for d and q."
    TITLE_HELP: ClassVar[str] = "Title of the page."
    BATCH_HELP: ClassVar[str] = "JSON file with one object (kind, owner, title) per page."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."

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
        """Give the method Typer runs for ``hscaffold spec new``.

        Returns:
            Callable[..., None]: The bound ``new`` method.
        """
        return self.new

    def new(
        self,
        ctx: typer.Context,
        kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None,
        owner: Annotated[Optional[str], typer.Option("--owner", help=SpecNewCommand.OWNER_HELP)] = None,
        title: Annotated[Optional[str], typer.Option("--title", help=SpecNewCommand.TITLE_HELP)] = None,
        batch: Annotated[Optional[str], typer.Option("--batch", help=SpecNewCommand.BATCH_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecNewCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Create one specification page, or the pages of a batch file.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (Optional[str]): Kind of the page.
            owner (Optional[str]): Capability that owns the page.
            title (Optional[str]): Title of the page.
            batch (Optional[str]): JSON file with one object per page.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
        """
        self.logger.debug("Spec new, kind %s, owner %s, batch %s, folder %s.", kind, owner, batch, folder)
        code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)
        self._leave(ctx, code)
