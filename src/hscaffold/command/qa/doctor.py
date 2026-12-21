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
from hscaffold.module.qa.runner.doctor.doctor import QaDoctor


class QaDoctorCommand(LifecycleCommand):
    """Command class of ``hscaffold qa doctor``, which holds no logic and calls ``QaDoctor``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        ALLOWLIST_HELP (str): Help of the ``--allowlist`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "doctor"
    HELP: ClassVar[str] = "Check the egress allowlist, the spec canary and the container runtime of the QA runner."
    ALLOWLIST_HELP: ClassVar[str] = "Egress allowlist file to check. The shipped allowlist when omitted."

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
        """Give the method Typer runs for ``hscaffold qa doctor``.

        Returns:
            Callable[..., None]: The bound ``doctor`` method.
        """
        return self.doctor

    def doctor(
        self,
        ctx: typer.Context,
        allowlist: Annotated[Optional[Path], typer.Option("--allowlist", help=QaDoctorCommand.ALLOWLIST_HELP)] = None,
    ) -> None:
        """Check that the isolated runner keeps its promises.

        Args:
            ctx (typer.Context): Context of the invocation.
            allowlist (Optional[Path]): Allowlist file to check, the shipped one when ``None``.

        Notes:
            - Usage: ``hscaffold qa doctor [--allowlist <file>]``.
            - Exit codes: 0 when the three isolation checks pass, 1 otherwise.
        """
        self.logger.debug("Qa doctor, allowlist %s.", allowlist)
        code = asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())
        self._leave(ctx, code)
