from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.model.module.spec.impact.enums import SpecImpactFormat
from hscaffold.module.spec.impact.impact import SpecImpact


class SpecImpactCommand(LifecycleCommand):
    """Command class of ``hscaffold spec impact``, which holds no logic and calls ``SpecImpact``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        ID_HELP (str): Help of the ID argument.
        FORMAT_HELP (str): Help of the ``--format`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "impact"
    HELP: ClassVar[str] = "List every page, ticket, task, test and file that cites an ID."
    ID_HELP: ClassVar[str] = "ID to look for, such as BR-F4-08. Repeat it for several."
    FORMAT_HELP: ClassVar[str] = "Format of the list, text or json."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."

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
        """Give the method Typer runs for ``hscaffold spec impact``.

        Returns:
            Callable[..., None]: The bound ``impact`` method.
        """
        return self.impact

    def impact(
        self,
        ctx: typer.Context,
        spec_ids: Annotated[List[str], typer.Argument(metavar="ID", help=SpecImpactCommand.ID_HELP)],
        output_format: Annotated[
            SpecImpactFormat, typer.Option("--format", help=SpecImpactCommand.FORMAT_HELP)
        ] = SpecImpactFormat.TEXT,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecImpactCommand.FOLDER_HELP)] = None,
    ) -> None:
        """List what cites one or several IDs.

        Args:
            ctx (typer.Context): Context of the invocation.
            spec_ids (List[str]): The IDs to look for.
            output_format (SpecImpactFormat): Format of the list, ``text`` or ``json``.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec impact <ID>... [--folder <path>] [--format text|json]``, which prints one
              ``<path>  line <line>  <kind>  <ids>`` line per citation, or ``Nothing cites <ids>.``.
            - With ``--format json`` it prints an array of objects with the keys ``kind``, ``path``, ``line``,
              ``ids`` and ``task``.
            - Exit codes: 0 when the list is printed, an empty one included.
            - Exit code 1 for a module that is off or a record of IDs that cannot be read.
            - Exit code 2 for an ID that is not allocated, no usable ``harness.yaml``, a folder that is missing or
              invalid, a page that is not UTF-8, or a usage error.
        """
        self.logger.debug("Spec impact, ids %s, format %s, folder %s.", spec_ids, output_format, folder)
        code = SpecImpact(self._roots(), folder).impact(spec_ids, output_format)
        self._leave(ctx, code)
