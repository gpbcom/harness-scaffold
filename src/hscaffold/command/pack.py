from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.pack.install.install import PackInstall


class PackCommand(LifecycleCommand):
    """Command class of ``hscaffold pack``, which holds no logic and calls the pack module.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        ADD_HELP (str): Help of ``pack add``.
        UPDATE_HELP (str): Help of ``pack update``.
        REMOVE_HELP (str): Help of ``pack remove``.
        KIND_HELP (str): Help of the kind argument.
        SOURCE_HELP (str): Help of the source argument.
        PACK_NAME_HELP (str): Help of the pack name argument.
        VERSION_HELP (str): Help of the ``--version`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str] = "Choose the skill, hook and MCP server packs of the project: add, update and remove."
    ADD_HELP: ClassVar[str] = "Add a pack from a source, after a preview."
    UPDATE_HELP: ClassVar[str] = "Update an installed pack, after a preview."
    REMOVE_HELP: ClassVar[str] = "Remove an installed pack."
    KIND_HELP: ClassVar[str] = "Kind of the pack: skill, hook or mcp-server."
    SOURCE_HELP: ClassVar[str] = "Source of the pack: a git URL or a registry name."
    PACK_NAME_HELP: ClassVar[str] = "Name of the installed pack."
    VERSION_HELP: ClassVar[str] = "Version of the pack."
    YES_HELP: ClassVar[str] = "Apply without asking. Only a person may pass it."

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
        """Give the method Typer runs for ``hscaffold pack``.

        Returns:
            Callable[..., None]: The bound ``add`` method.
        """
        return self.add

    def register(self, app: typer.Typer) -> None:
        """Add the ``pack`` group, with its three commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="add", help=self.ADD_HELP)(self.add)
        group.command(name="update", help=self.UPDATE_HELP)(self.update)
        group.command(name="remove", help=self.REMOVE_HELP)(self.remove)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def add(
        self,
        ctx: typer.Context,
        kind: Annotated[PackKind, typer.Argument(metavar="KIND", help=PackCommand.KIND_HELP)],
        source: Annotated[str, typer.Argument(metavar="SOURCE", help=PackCommand.SOURCE_HELP)],
        version: Annotated[Optional[str], typer.Option("--version", help=PackCommand.VERSION_HELP)] = None,
        yes: Annotated[bool, typer.Option("--yes", help=PackCommand.YES_HELP)] = False,
    ) -> None:
        """Add a pack of skills, hooks or MCP servers from a source.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (PackKind): Kind of the pack.
            source (str): Source of the pack.
            version (Optional[str]): Version to install, the latest when ``None``.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Pack add, kind %s, yes %s.", kind.value, yes)
        code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes))
        self._leave(ctx, code)

    def update(
        self,
        ctx: typer.Context,
        kind: Annotated[PackKind, typer.Argument(metavar="KIND", help=PackCommand.KIND_HELP)],
        name: Annotated[str, typer.Argument(metavar="NAME", help=PackCommand.PACK_NAME_HELP)],
        version: Annotated[Optional[str], typer.Option("--version", help=PackCommand.VERSION_HELP)] = None,
        yes: Annotated[bool, typer.Option("--yes", help=PackCommand.YES_HELP)] = False,
    ) -> None:
        """Update an installed pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (PackKind): Kind of the pack.
            name (str): Name of the pack.
            version (Optional[str]): Version to install, the latest when ``None``.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Pack update, kind %s, name %s, yes %s.", kind.value, name, yes)
        code = asyncio.run(PackInstall(self._roots().project).update(kind, name, version, yes))
        self._leave(ctx, code)

    def remove(
        self,
        ctx: typer.Context,
        kind: Annotated[PackKind, typer.Argument(metavar="KIND", help=PackCommand.KIND_HELP)],
        name: Annotated[str, typer.Argument(metavar="NAME", help=PackCommand.PACK_NAME_HELP)],
        yes: Annotated[bool, typer.Option("--yes", help=PackCommand.YES_HELP)] = False,
    ) -> None:
        """Remove an installed pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (PackKind): Kind of the pack.
            name (str): Name of the pack.
            yes (bool): Apply without asking.
        """
        self.logger.debug("Pack remove, kind %s, name %s, yes %s.", kind.value, name, yes)
        code = PackInstall(self._roots().project).remove(kind, name, yes)
        self._leave(ctx, code)
