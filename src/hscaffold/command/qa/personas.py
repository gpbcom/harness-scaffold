from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.qa.persona.flow import PersonaFlow


class QaPersonasCommand(LifecycleCommand):
    """Command class of ``hscaffold qa personas``, which holds no logic and calls ``PersonaFlow``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "personas"
    HELP: ClassVar[str] = "Draw the personas of the product from its specifications."
    DRY_RUN_HELP: ClassVar[str] = "Print the inventory and write nothing."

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
        """Give the method Typer runs for ``hscaffold qa personas``.

        Returns:
            Callable[..., None]: The bound ``personas`` method.
        """
        return self.personas

    def personas(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=QaPersonasCommand.DRY_RUN_HELP)] = False,
    ) -> None:
        """Draw the personas of the product from its specifications.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to print the inventory and write nothing.

        Notes:
            - Usage: ``hscaffold qa personas [--dry-run]``.
            - Exit codes: 0 on success, 1 for a module that is off or a record that was refused, 2 for a missing
              or invalid ``harness.yaml`` or a usage error.
        """
        self.logger.debug("Qa personas, dry run %s.", dry_run)
        self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas())
