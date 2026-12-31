from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate


class WorkflowCommand(LifecycleCommand):
    """Command class of ``hscaffold workflow``, which holds no logic and calls the workflow modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        UPDATE_HELP (str): Help of ``workflow update``.
        NEW_HELP (str): Help of ``workflow new``.
        CHECK_HELP (str): Help of ``workflow check``.
        EXPLAIN_HELP (str): Help of ``workflow explain``.
        DRY_RUN_HELP (str): Help of the ``--dry-run`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        ROLLBACK_HELP (str): Help of the ``--rollback`` option.
        FROM_HELP (str): Help of the ``--from`` option.
        NAME_HELP (str): Help of the ``--name`` option.
        COPY_HELP (str): Help of the ``--copy`` option.
        PACK_HELP (str): Help of the pack name argument.
        logger (Logger): Logger instance.

    Notes:
        - The names of the commands and options are Proposed (UC-F3-08, D43).
    """

    NAME: ClassVar[str] = "workflow"
    HELP: ClassVar[str] = "Manage the workflow packs and model catalogues: update, new, check and explain."
    UPDATE_HELP: ClassVar[str] = "Update the pinned workflow packs and model catalogues, after a preview."
    NEW_HELP: ClassVar[str] = "Write an extension of a shipped workflow pack into the project, to make your own."
    CHECK_HELP: ClassVar[str] = "Check that a workflow pack is valid."
    EXPLAIN_HELP: ClassVar[str] = "Draw the steps of a workflow pack as a Mermaid diagram."
    DRY_RUN_HELP: ClassVar[str] = "Show the preview and write nothing."
    YES_HELP: ClassVar[str] = "Write without asking. Only a person may pass it."
    ROLLBACK_HELP: ClassVar[str] = "Return one pack to its previous pin, after a preview."
    FROM_HELP: ClassVar[str] = "Name of the shipped pack to copy."
    NAME_HELP: ClassVar[str] = "Name of the copy, the name of the shipped pack when not given."
    COPY_HELP: ClassVar[str] = "Write the whole copy of the pack instead of an extension of it."
    PACK_HELP: ClassVar[str] = "Name of the workflow pack."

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
        """Give the method Typer runs for ``hscaffold workflow``.

        Returns:
            Callable[..., None]: The bound ``update`` method.
        """
        return self.update

    def register(self, app: typer.Typer) -> None:
        """Add the ``workflow`` group, with its four commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="update", help=self.UPDATE_HELP)(self.update)
        group.command(name="new", help=self.NEW_HELP)(self.new)
        group.command(name="check", help=self.CHECK_HELP)(self.check)
        group.command(name="explain", help=self.EXPLAIN_HELP)(self.explain)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def update(
        self,
        ctx: typer.Context,
        dry_run: Annotated[bool, typer.Option("--dry-run", help=WorkflowCommand.DRY_RUN_HELP)] = False,
        yes: Annotated[bool, typer.Option("--yes", help=WorkflowCommand.YES_HELP)] = False,
        rollback: Annotated[
            Optional[str], typer.Option("--rollback", metavar="PACK", help=WorkflowCommand.ROLLBACK_HELP)
        ] = None,
    ) -> None:
        """Update the workflow packs and model catalogues, or roll one back.

        Args:
            ctx (typer.Context): Context of the invocation.
            dry_run (bool): Whether to stop after the preview.
            yes (bool): Write without asking.
            rollback (Optional[str]): Pack to return to its previous pin, ``None`` to update.
        """
        self.logger.debug("Workflow update, dry run %s, yes %s, rollback %s.", dry_run, yes, rollback)
        flow = WorkflowUpdate(self._roots().project, dry_run=dry_run, assume_yes=yes)
        code = asyncio.run(flow.update(rollback))
        self._leave(ctx, code)

    def new(
        self,
        ctx: typer.Context,
        source: Annotated[str, typer.Option("--from", help=WorkflowCommand.FROM_HELP)] = "default",
        name: Annotated[Optional[str], typer.Option("--name", help=WorkflowCommand.NAME_HELP)] = None,
        copy: Annotated[bool, typer.Option("--copy", help=WorkflowCommand.COPY_HELP)] = False,
        yes: Annotated[bool, typer.Option("--yes", help=WorkflowCommand.YES_HELP)] = False,
    ) -> None:
        """Write an extension, or with ``--copy`` a whole copy, of a shipped workflow pack into the project.

        Args:
            ctx (typer.Context): Context of the invocation.
            source (str): Name of the shipped pack.
            name (Optional[str]): Name of the new pack, that of the shipped pack when ``None``.
            copy (bool): Whether to write the whole copy instead of an extension.
            yes (bool): Write without asking.
        """
        self.logger.debug("Workflow new, from %s, name %s, copy %s, yes %s.", source, name, copy, yes)
        code = CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy)
        self._leave(ctx, code)

    def check(
        self,
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(metavar="NAME", help=WorkflowCommand.PACK_HELP)] = "default",
    ) -> None:
        """Check a workflow pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (str): Name of the pack.
        """
        self.logger.debug("Workflow check, name %s.", name)
        code = CustomWorkflow(self._roots().project).check(name)
        self._leave(ctx, code)

    def explain(
        self,
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(metavar="NAME", help=WorkflowCommand.PACK_HELP)] = "default",
    ) -> None:
        """Draw the steps of a workflow pack.

        Args:
            ctx (typer.Context): Context of the invocation.
            name (str): Name of the pack.
        """
        self.logger.debug("Workflow explain, name %s.", name)
        code = CustomWorkflow(self._roots().project).explain(name)
        self._leave(ctx, code)
