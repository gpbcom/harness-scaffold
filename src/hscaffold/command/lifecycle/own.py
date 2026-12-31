from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.lifecycle.own.own import OwnFlow


class OwnCommand(LifecycleCommand):
    """Command class of ``hscaffold own``, which holds no logic and calls the own flow.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        ADD_HELP (str): Help of ``own add``.
        REMOVE_HELP (str): Help of ``own remove``.
        PATH_HELP (str): Help of the path argument.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "own"
    HELP: ClassVar[str] = "Mark a file of an AI tool's folder team-owned, or take it out of the manifest."
    ADD_HELP: ClassVar[str] = "Mark a file of an AI tool's folder team-owned, so it is never rewritten."
    REMOVE_HELP: ClassVar[str] = "Take a team-owned file out of the manifest, and keep the file."
    PATH_HELP: ClassVar[str] = "Path of the file."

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
        """Give the method Typer runs for ``hscaffold own``.

        Returns:
            Callable[..., None]: The bound ``add`` method.
        """
        return self.add

    def register(self, app: typer.Typer) -> None:
        """Add the ``own`` group, with its two sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="add", help=self.ADD_HELP)(self.add)
        group.command(name="remove", help=self.REMOVE_HELP)(self.remove)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def add(
        self,
        ctx: typer.Context,
        path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)],
    ) -> None:
        """Mark a file team-owned.

        Args:
            ctx (typer.Context): Context of the invocation.
            path (str): Path of the file.
        """
        self.logger.debug("Own add, path %s.", path)
        code = asyncio.run(OwnFlow(self._roots()).add(path))
        self._leave(ctx, code)

    def remove(
        self,
        ctx: typer.Context,
        path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)],
    ) -> None:
        """Take a team-owned file out of the manifest.

        Args:
            ctx (typer.Context): Context of the invocation.
            path (str): Path of the file.
        """
        self.logger.debug("Own remove, path %s.", path)
        code = asyncio.run(OwnFlow(self._roots()).remove(path))
        self._leave(ctx, code)
