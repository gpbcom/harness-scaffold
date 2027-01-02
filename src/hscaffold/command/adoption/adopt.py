from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.flow.flow import AdoptFlow


class AdoptCommand(LifecycleCommand):
    """Command class of ``hscaffold adopt``, which holds no logic and calls the adoption flow.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCAN_ONLY_HELP (str): Help of the ``--scan-only`` option.
        IMPORT_FROM_HELP (str): Help of the ``--from`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        TICKETS_HELP (str): Help of the ``--tickets`` option.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold adopt [--scan-only] [--from bmad|openspec] [--tickets] [--yes] [--dry-run]``, run in the
          project's folder.
        - ``--tickets`` only carries the open tickets of another harness over.
        - ``--yes`` confirms the installation without a question.
        - ``--dry-run`` shows the files the installation would write and replace, and writes nothing.
        - Exit codes: 0 after the scan or for a project already managed and left unchanged, 1 when nothing is found.
        - Exit code 2 for a usage error, 130 when cancelled.
        - The adoption is asynchronous: the command runs it with one ``asyncio.run``.
    """

    NAME: ClassVar[str] = "adopt"
    HELP: ClassVar[str] = "Scan an existing project and adopt it into the harness."
    SCAN_ONLY_HELP: ClassVar[str] = "Scan the project and write nothing."
    IMPORT_FROM_HELP: ClassVar[str] = "Import a BMAD or OpenSpec project into the specifications."
    YES_HELP: ClassVar[str] = "Confirm the installation without a question."
    DRY_RUN_HELP: ClassVar[str] = "Show the files the installation would write and replace, and write nothing."
    TICKETS_HELP: ClassVar[str] = "Carry the open tickets of the other harness over, at the step they reached."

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
        """Give the method Typer runs for ``hscaffold adopt``.

        Returns:
            Callable[..., None]: The bound ``adopt`` method.
        """
        return self.adopt

    def adopt(
        self,
        ctx: typer.Context,
        scan_only: Annotated[bool, typer.Option("--scan-only", help=AdoptCommand.SCAN_ONLY_HELP)] = False,
        import_from: Annotated[
            Optional[ImportSource], typer.Option("--from", help=AdoptCommand.IMPORT_FROM_HELP)
        ] = None,
        assume_yes: Annotated[bool, typer.Option("--yes", help=AdoptCommand.YES_HELP)] = False,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=AdoptCommand.DRY_RUN_HELP)] = False,
        tickets: Annotated[bool, typer.Option("--tickets", help=AdoptCommand.TICKETS_HELP)] = False,
    ) -> None:
        """Scan and adopt the project of the current folder, or carry its open tickets over.

        Args:
            ctx (typer.Context): Context of the invocation.
            scan_only (bool): Whether to scan and write nothing.
            import_from (Optional[ImportSource]): The tool whose project is imported, ``None`` for no import.
            assume_yes (bool): Whether to confirm the installation without a question.
            dry_run (bool): Whether to show what the installation would do and write nothing.
            tickets (bool): Whether to only carry the open tickets of another harness over.
        """
        self.logger.debug(
            "Adopt, scan only %s, import from %s, yes %s, dry run %s, tickets %s.",
            scan_only,
            import_from,
            assume_yes,
            dry_run,
            tickets,
        )
        flow = AdoptFlow(
            scan_only=scan_only, import_from=import_from, assume_yes=assume_yes, dry_run=dry_run, tickets=tickets
        )
        self._leave(ctx, asyncio.run(flow.adopt()))
