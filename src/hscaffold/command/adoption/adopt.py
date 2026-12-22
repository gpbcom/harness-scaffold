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
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold adopt [--scan-only] [--from bmad|openspec]``, run in the project's folder.
        - Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found.
        - Exit code 2 for a usage error, 130 when cancelled.
        - The adoption is asynchronous: the command runs it with one ``asyncio.run``.
    """

    NAME: ClassVar[str] = "adopt"
    HELP: ClassVar[str] = "Scan an existing project and adopt it into the harness."
    SCAN_ONLY_HELP: ClassVar[str] = "Scan the project and write nothing."
    IMPORT_FROM_HELP: ClassVar[str] = "Import a BMAD or OpenSpec project into the specifications."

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
    ) -> None:
        """Scan the project of the current folder, then adopt it unless ``--scan-only`` is given.

        Args:
            ctx (typer.Context): Context of the invocation.
            scan_only (bool): Whether to scan and write nothing.
            import_from (Optional[ImportSource]): The tool whose project is imported, ``None`` for no import.
        """
        self.logger.debug("Adopt, scan only %s, import from %s.", scan_only, import_from)
        self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))
