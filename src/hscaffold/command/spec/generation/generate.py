from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.spec.generation.generation import SpecGeneration


class SpecGenerateCommand(LifecycleCommand):
    """Command class of ``hscaffold spec generate``, which holds no logic and calls ``SpecGeneration``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FROM_HELP (str): Help of the ``--from`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "generate"
    HELP: ClassVar[str] = "Generate the specifications from the confirmed interview record."
    FROM_HELP: ClassVar[str] = "The interview record, docs/INTERVIEW.md when omitted."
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
        """Give the method Typer runs for ``hscaffold spec generate``.

        Returns:
            Callable[..., None]: The bound ``generate`` method.
        """
        return self.generate

    def register(self, app: typer.Typer) -> None:
        """Add the ``generate`` sub-command to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        app.command(name=self.NAME, help=self.HELP)(self.generate)
        self.logger.debug("Registered the %s command.", self.NAME)

    def generate(
        self,
        ctx: typer.Context,
        record: Annotated[Optional[str], typer.Option("--from", help=SpecGenerateCommand.FROM_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGenerateCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Generate the specifications from the interview record.

        Args:
            ctx (typer.Context): Context of the invocation.
            record (Optional[str]): The interview record, ``docs/INTERVIEW.md`` when ``None``.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec generate [--from <record>] [--folder <path>]``.
            - Exit codes: 0 when the specifications are generated.
            - Exit code 1 for a failed generation.
            - Exit code 2 for a missing, unparsable or unconfirmed record, or for no AI tool, and nothing is written.
        """
        self.logger.debug("Spec generate, record %s, folder %s.", record, folder)
        code = SpecGeneration(self._roots(), record, folder).generate()
        self._leave(ctx, code)
