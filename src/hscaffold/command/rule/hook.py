from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.module.rule.hook.enums import HookMode, HookName
from hscaffold.module.rule.hook.flow import HookFlow


class HookCommand(LifecycleCommand):
    """Command class of ``hscaffold hook``, which holds no logic and calls ``HookFlow``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        NAME_HELP (str): Help of the hook name argument.
        LIST_HELP (str): Help of the ``--list`` option.
        TOOL_HELP (str): Help of the ``--tool`` option.
        MODE_HELP (str): Help of the ``--mode`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "hook"
    HELP: ClassVar[str] = "Run a hook of the catalogue, with the AI tool's event on the standard input."
    NAME_HELP: ClassVar[str] = "Name of the hook to run."
    LIST_HELP: ClassVar[str] = "List the hooks of the catalogue and exit."
    TOOL_HELP: ClassVar[str] = "AI coding tool that sends the event."
    MODE_HELP: ClassVar[str] = "Mode of the hook, local or ci."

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
        """Give the method Typer runs for ``hscaffold hook``.

        Returns:
            Callable[..., None]: The bound ``hook`` method.
        """
        return self.hook

    def hook(
        self,
        ctx: typer.Context,
        name: Annotated[Optional[HookName], typer.Argument(help=HookCommand.NAME_HELP)] = None,
        show_list: Annotated[bool, typer.Option("--list", help=HookCommand.LIST_HELP)] = False,
        tool: Annotated[str, typer.Option("--tool", help=HookCommand.TOOL_HELP)] = "claude-code",
        mode: Annotated[HookMode, typer.Option("--mode", help=HookCommand.MODE_HELP)] = HookMode.LOCAL,
    ) -> None:
        """Run a hook of the catalogue.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (Optional[HookName]): Name of the hook, a string enum that Click checks against the catalogue.
            show_list (bool): Whether to list the hooks.
            tool (str): AI coding tool that sends the event.
            mode (HookMode): Mode of the hook, local or ci.
        """
        self.logger.debug("Hook %s, tool %s, mode %s, list %s.", name, tool, mode, show_list)
        self._leave(ctx, HookFlow().answer(name, show_list, tool, mode))
