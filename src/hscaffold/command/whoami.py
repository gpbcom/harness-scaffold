from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.module.lifecycle.whoami.whoami import Whoami


class WhoamiCommand(LifecycleCommand):
    """Command class of ``hscaffold whoami``, which holds no logic and calls the whoami module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SET_HELP (str): Help of the ``--set`` option.
        lookup (Optional[AdapterLookup]): Adapter lookup to use, ``None`` lets the module build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "whoami"
    HELP: ClassVar[str] = "Show who you are on this project, the verified account and the handle, or set the handle."
    SET_HELP: ClassVar[str] = "Handle to record as yours in the personal settings."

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
        """Give the method Typer runs for ``hscaffold whoami``.

        Returns:
            Callable[..., None]: The bound ``whoami`` method.
        """
        return self.whoami

    def whoami(
        self,
        ctx: typer.Context,
        handle: Annotated[Optional[str], typer.Option("--set", help=WhoamiCommand.SET_HELP)] = None,
    ) -> None:
        """Show or set who you are on the project.

        Args:
            ctx (typer.Context): Context of the invocation.
            handle (Optional[str]): Handle to record, nothing is recorded when ``None``.
        """
        self.logger.debug("Whoami, set %s.", handle)
        code = asyncio.run(Whoami(self._roots(), self.lookup).whoami(handle))
        self._leave(ctx, code)
