from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.spec.check.check import SpecCheck


class SpecCheckCommand(LifecycleCommand):
    """Command class of ``hscaffold spec check``, which holds no logic and calls the check module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold spec check [--folder <path>]``, which prints nothing with no finding, else one
          ``FAIL  <page>  line <line>  <check>  <message>`` line per finding.
        - Exit codes: 0 with no breach.
        - Exit code 1 with a breach or a module that is off.
        - Exit code 2 when the check could not run: no ``harness.yaml``, no folder, an invalid folder or an
          unreadable page.
    """

    NAME: ClassVar[str] = "check"
    HELP: ClassVar[str] = "Check the specifications: sections, IDs, links, navigation and flowcharts."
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
        """Give the method Typer runs for ``hscaffold spec check``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def check(
        self,
        ctx: typer.Context,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCheckCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Check the specifications folder.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
        """
        self.logger.debug("Spec check, folder %s.", folder)
        code = SpecCheck(self._roots(), folder).check()
        self._leave(ctx, code)
