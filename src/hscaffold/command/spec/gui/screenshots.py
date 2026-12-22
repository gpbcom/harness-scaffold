from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.spec.screenshot.enums import ScreenshotReportFormat
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots


class SpecScreenshotsCommand(LifecycleCommand):
    """Command class of ``hscaffold spec gui screenshots``, which holds no logic and calls ``SpecScreenshots``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCREEN_HELP (str): Help of the ``--screen`` option.
        DEVICE_HELP (str): Help of the ``--device`` option.
        THEME_HELP (str): Help of the ``--theme`` option.
        FORCE_HELP (str): Help of the ``--force`` option.
        FORMAT_HELP (str): Help of the ``--format`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "screenshots"
    HELP: ClassVar[str] = "Take the screenshot of every mock-up at each device and theme."
    SCREEN_HELP: ClassVar[str] = "Take only this screen, such as S-F1-01."
    DEVICE_HELP: ClassVar[str] = "Take only at this device."
    THEME_HELP: ClassVar[str] = "Take only in this theme."
    FORCE_HELP: ClassVar[str] = "Take again the screenshots that are already written."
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
        """Give the method Typer runs for ``hscaffold spec gui screenshots``.

        Returns:
            Callable[..., None]: The bound ``screenshots`` method.
        """
        return self.screenshots

    def register(self, app: typer.Typer) -> None:
        """Add the ``screenshots`` command to the ``gui`` group.

        Args:
            app (typer.Typer): The ``gui`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.screenshots)
        self.logger.debug("Registered the %s command.", self.NAME)

    def screenshots(
        self,
        ctx: typer.Context,
        screen: Annotated[Optional[str], typer.Option("--screen", help=SpecScreenshotsCommand.SCREEN_HELP)] = None,
        device: Annotated[Optional[str], typer.Option("--device", help=SpecScreenshotsCommand.DEVICE_HELP)] = None,
        theme: Annotated[Optional[str], typer.Option("--theme", help=SpecScreenshotsCommand.THEME_HELP)] = None,
        force: Annotated[bool, typer.Option("--force", help=SpecScreenshotsCommand.FORCE_HELP)] = False,
        report_format: Annotated[
            ScreenshotReportFormat, typer.Option("--format", help=SpecScreenshotsCommand.FORMAT_HELP)
        ] = ScreenshotReportFormat.TEXT,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecScreenshotsCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Take the screenshots of the mock-ups.

        Args:
            ctx (typer.Context): Context of the invocation.
            screen (Optional[str]): ID of the only screen to take, every screen when ``None``.
            device (Optional[str]): The only device to take at, every device when ``None``.
            theme (Optional[str]): The only theme to take in, every theme when ``None``.
            force (bool): Whether to take again the screenshots already written.
            report_format (ScreenshotReportFormat): Format of the report, ``text`` or ``json``.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec gui screenshots [--screen <ID>] [--device <name>] [--theme <name>]
              [--force] [--format text|json] [--folder <path>]``.
            - Exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off.
            - Exit code 1 when one failed.
            - Exit code 2 for no browser, no usable ``harness.yaml`` or a usage error.
        """
        self.logger.debug("Spec gui screenshots, screen %s, device %s, theme %s.", screen, device, theme)
        code = SpecScreenshots(
            self._roots(), self.version.read(), folder, screen, device, theme, force, report_format
        ).screenshots()
        self._leave(ctx, code)
