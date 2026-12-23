from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.publication.publication import BranchPublication


class PublishCommand(LifecycleCommand):
    """Command class of ``hscaffold board publish``, which holds no logic.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        TITLE_HELP (str): Help of the ``--title`` option.
        BODY_FILE_HELP (str): Help of the ``--body-file`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "publish"
    HELP: ClassVar[str] = "Push the current branch and open its pull request with the automerge label."
    TITLE_HELP: ClassVar[str] = "Title of the pull request, the branch name when left out."
    BODY_FILE_HELP: ClassVar[str] = "File that holds the body of the pull request, in UTF-8."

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
        """Give the method Typer runs for ``hscaffold board publish``.

        Returns:
            Callable[..., None]: The bound ``publish`` method.
        """
        return self.publish

    def register(self, app: typer.Typer) -> None:
        """Add the ``publish`` command to the ``board`` group.

        Args:
            app (typer.Typer): The ``board`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.publish)
        self.logger.debug("Registered the %s command.", self.NAME)

    def publish(
        self,
        ctx: typer.Context,
        title: Annotated[Optional[str], typer.Option("--title", help=PublishCommand.TITLE_HELP)] = None,
        body_file: Annotated[Optional[Path], typer.Option("--body-file", help=PublishCommand.BODY_FILE_HELP)] = None,
    ) -> None:
        """Push the current branch and open its pull request.

        Args:
            ctx (typer.Context): Context of the invocation.
            title (Optional[str]): The title of the pull request, or ``None`` for the branch name.
            body_file (Optional[Path]): The file that holds the body, or ``None`` for an empty body.
        """
        self.logger.debug("Publish the current branch.")
        code = asyncio.run(BranchPublication(self._roots().project, title, body_file).publish())
        self._leave(ctx, ExitCode(code))
