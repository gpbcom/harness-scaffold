from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from hscaffold.module.spec.freshness.freshness import SpecFreshness


class SpecGuiCheckCommand(LifecycleCommand):
    """Command class of ``hscaffold spec gui check``, which holds no logic and calls ``SpecFreshness``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        SCREEN_HELP (str): Help of the ``--screen`` option.
        CHANGED_HELP (str): Help of the ``--changed`` option.
        BASE_HELP (str): Help of the ``--base`` option.
        FORMAT_HELP (str): Help of the ``--format`` option.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "check"
    HELP: ClassVar[str] = "Check that every screen state has a fresh mock-up and screenshot."
    SCREEN_HELP: ClassVar[str] = "Check only this screen, such as S-F1-01."
    CHANGED_HELP: ClassVar[str] = "Check only what changed since --base."
    BASE_HELP: ClassVar[str] = "Git reference the changes are counted from, with --changed."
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
        """Give the method Typer runs for ``hscaffold spec gui check``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def register(self, app: typer.Typer) -> None:
        """Add the ``check`` command to the ``gui`` group.

        Args:
            app (typer.Typer): The ``gui`` group.
        """
        app.command(name=self.NAME, help=self.HELP)(self.check)
        self.logger.debug("Registered the %s command.", self.NAME)

    def check(
        self,
        ctx: typer.Context,
        screen: Annotated[Optional[str], typer.Option("--screen", help=SpecGuiCheckCommand.SCREEN_HELP)] = None,
        changed: Annotated[bool, typer.Option("--changed", help=SpecGuiCheckCommand.CHANGED_HELP)] = False,
        base: Annotated[Optional[str], typer.Option("--base", help=SpecGuiCheckCommand.BASE_HELP)] = None,
        report_format: Annotated[
            FreshnessReportFormat, typer.Option("--format", help=SpecGuiCheckCommand.FORMAT_HELP)
        ] = FreshnessReportFormat.TEXT,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGuiCheckCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Check the mock-ups and screenshots of the screens.

        Args:
            ctx (typer.Context): Context of the invocation.
            screen (Optional[str]): ID of the only screen to check, every screen when ``None``.
            changed (bool): Whether to check only what changed since the base.
            base (Optional[str]): Git reference the changes are counted from.
            report_format (FreshnessReportFormat): Format of the report, ``text`` or ``json``.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json]
              [--folder <path>]``.
            - Exit codes: 0 when the check is clean or the capability is off.
            - Exit code 1 with a ``FAIL`` finding, or when ``modules.specs`` is false.
            - Exit code 2 when the check cannot run: no usable ``harness.yaml``, a missing or invalid folder, an
              unreadable page or Git base, or wrong options.
        """
        self.logger.debug("Spec gui check, screen %s, changed %s, base %s.", screen, changed, base)
        code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check()
        self._leave(ctx, code)
