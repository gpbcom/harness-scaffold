from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.lifecycle.company.update.update import CompanyUpdate


class CompanyCommand(LifecycleCommand):
    """Command class of ``hscaffold company``, which holds no logic and calls the company update module.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        UPDATE_HELP (str): Help of ``company update``.
        ROLLBACK_HELP (str): Help of the ``--rollback`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "company"
    HELP: ClassVar[str] = "Manage the company configuration that harness.yaml extends."
    UPDATE_HELP: ClassVar[str] = "Show the newer company configuration and take it once you confirm."
    ROLLBACK_HELP: ClassVar[str] = "Go back to the previous pin of the company configuration."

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
        """Give the method Typer runs for ``hscaffold company``.

        Returns:
            Callable[..., None]: The bound ``update`` method.
        """
        return self.update

    def register(self, app: typer.Typer) -> None:
        """Add the ``company`` group, with its ``update`` command, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="update", help=self.UPDATE_HELP)(self.update)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def update(
        self,
        ctx: typer.Context,
        rollback: Annotated[bool, typer.Option("--rollback", help=CompanyCommand.ROLLBACK_HELP)] = False,
    ) -> None:
        """Take a newer company configuration, or go back to the previous one.

        Args:
            ctx (typer.Context): Context of the invocation.
            rollback (bool): Whether to go back to the previous pin.
        """
        self.logger.debug("Company update, rollback %s.", rollback)
        code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback))
        self._leave(ctx, code)
