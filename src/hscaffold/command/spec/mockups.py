from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.spec.gui.check import SpecGuiCheckCommand
from hscaffold.command.spec.gui.screenshots import SpecScreenshotsCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.spec.mockup.enums import MockupReportFormat
from hscaffold.module.spec.mockup.mockup import SpecMockups


class SpecMockupsCommand(LifecycleCommand):
    """Command class of ``hscaffold spec gui``, which holds no logic and calls ``SpecMockups``.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        MOCKUPS_HELP (str): Help of ``spec gui mockups``.
        SCREEN_HELP (str): Help of the ``--screen`` option.
        STATE_HELP (str): Help of the ``--state`` option.
        PERSONA_HELP (str): Help of the ``--persona`` option.
        INTERFACE_HELP (str): Help of the ``--interface`` option.
        FORCE_HELP (str): Help of the ``--force`` option.
        FORMAT_HELP (str): Help of the ``--format`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "gui"
    HELP: ClassVar[str] = "Draw the mock-ups of the graphical interfaces and take their screenshots."
    MOCKUPS_HELP: ClassVar[str] = "Draw the mock-up of every state of every screen."
    SCREEN_HELP: ClassVar[str] = "Draw only this screen, such as S-F1-01."
    STATE_HELP: ClassVar[str] = "Draw only this state of the screen."
    PERSONA_HELP: ClassVar[str] = "Draw only for this persona."
    INTERFACE_HELP: ClassVar[str] = "Draw only for this graphical interface."
    FORCE_HELP: ClassVar[str] = "Draw again the mock-ups that are already written."
    FORMAT_HELP: ClassVar[str] = "Format of the report, text or json."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."

    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold spec gui mockups``.

        Returns:
            Callable[..., None]: The bound ``mockups`` method.
        """
        return self.mockups

    def register(self, app: typer.Typer) -> None:
        """Add the ``gui`` group, with its ``mockups``, ``screenshots`` and ``check`` commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="mockups", help=self.MOCKUPS_HELP)(self.mockups)
        SpecScreenshotsCommand(version=self.version).register(group)
        SpecGuiCheckCommand(version=self.version).register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def mockups(
        self,
        ctx: typer.Context,
        screen: Annotated[Optional[str], typer.Option("--screen", help=SpecMockupsCommand.SCREEN_HELP)] = None,
        state: Annotated[Optional[str], typer.Option("--state", help=SpecMockupsCommand.STATE_HELP)] = None,
        persona: Annotated[Optional[str], typer.Option("--persona", help=SpecMockupsCommand.PERSONA_HELP)] = None,
        interface: Annotated[Optional[str], typer.Option("--interface", help=SpecMockupsCommand.INTERFACE_HELP)] = None,
        force: Annotated[bool, typer.Option("--force", help=SpecMockupsCommand.FORCE_HELP)] = False,
        report_format: Annotated[
            MockupReportFormat, typer.Option("--format", help=SpecMockupsCommand.FORMAT_HELP)
        ] = MockupReportFormat.TEXT,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecMockupsCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Draw the mock-ups of the screens.

        Args:
            ctx (typer.Context): Context of the invocation.
            screen (Optional[str]): ID of the only screen to draw, every screen when ``None``.
            state (Optional[str]): The only state to draw, every state when ``None``.
            persona (Optional[str]): ID of the only persona to draw for, every persona when ``None``.
            interface (Optional[str]): Name of the only interface to draw for, every one when ``None``.
            force (bool): Whether to draw again the mock-ups already written.
            report_format (MockupReportFormat): Format of the report, ``text`` or ``json``.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>]
              [--interface <name>] [--force] [--format text|json] [--folder <path>]``.
            - Exit codes: 0 when every mock-up is written or kept, or the capability is off.
            - Exit code 1 for a failed state or real-looking personal data.
            - Exit code 2 for no browser, no usable ``harness.yaml`` or a usage error.
        """
        self.logger.debug("Spec gui mockups, screen %s, state %s, folder %s.", screen, state, folder)
        code = SpecMockups(
            self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format
        ).mockups()
        self._leave(ctx, code)
