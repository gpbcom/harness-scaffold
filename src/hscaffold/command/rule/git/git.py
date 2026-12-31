from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.rule.hook.git.flow.flow import GitHookFlow


class GitHookCommand(LifecycleCommand):
    """Command class of ``hscaffold git-hook``, which holds no logic and calls ``GitHookFlow``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        NAME_HELP (str): Help of the hook name argument.
        ARGUMENTS_HELP (str): Help of the arguments Git gives the hook.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "git-hook"
    HELP: ClassVar[str] = "Answer a Git hook of the project, pre-commit or pre-push."
    NAME_HELP: ClassVar[str] = "Name Git gives the hook, pre-commit or pre-push."
    ARGUMENTS_HELP: ClassVar[str] = "Arguments Git gives the hook, accepted and not read."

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
        """Give the method Typer runs for ``hscaffold git-hook``.

        Returns:
            Callable[..., None]: The bound ``git_hook`` method.
        """
        return self.git_hook

    def git_hook(
        self,
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(help=GitHookCommand.NAME_HELP)],
        arguments: Annotated[Optional[List[str]], typer.Argument(help=GitHookCommand.ARGUMENTS_HELP)] = None,
    ) -> None:
        """Answer a Git hook.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (str): Name of the hook.
            arguments (Optional[List[str]]): Arguments Git gives the hook, such as the remote of a push.
        """
        self.logger.debug("Git hook %s, arguments %s.", name, len(arguments or []))
        self._leave(ctx, GitHookFlow().answer(name))
