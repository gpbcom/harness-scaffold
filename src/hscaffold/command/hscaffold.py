from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import Annotated, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.adoption.adopt import AdoptCommand
from hscaffold.command.board.board import BoardCommand
from hscaffold.command.claim import ClaimCommand
from hscaffold.command.credential.credential import CredentialsCommand
from hscaffold.command.lifecycle.company.company import CompanyCommand
from hscaffold.command.lifecycle.doctor import DoctorCommand
from hscaffold.command.lifecycle.own import OwnCommand
from hscaffold.command.lifecycle.uninstall import UninstallCommand
from hscaffold.command.lifecycle.upgrade import UpgradeCommand
from hscaffold.command.mcp.mcp import McpCommand
from hscaffold.command.pack import PackCommand
from hscaffold.command.qa.qa import QaCommand
from hscaffold.command.rule.git.git import GitHookCommand
from hscaffold.command.rule.hook import HookCommand
from hscaffold.command.rule.rule import RuleCommand
from hscaffold.command.rule.status import StatusLineCommand
from hscaffold.command.setup.init import InitCommand
from hscaffold.command.setup.interview import InterviewCommand
from hscaffold.command.spec.spec import SpecCommand
from hscaffold.command.telemetry.telemetry import TelemetryCommand
from hscaffold.command.ticket.ticket import TicketCommand
from hscaffold.command.whoami import WhoamiCommand
from hscaffold.command.workflow import WorkflowCommand
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.module.board.schedule.mark.mark import ScheduledMark
from hscaffold.module.telemetry.telemetry import Telemetry


class HscaffoldCommand:
    """Root command class of ``hscaffold``, with its Typer application and the console-script entry.

    Attributes:
        NAME (str): Name of the command line.
        HELP (str): Help of the command line.
        VERSION_HELP (str): Help of the ``--version`` option.
        version (PackageVersion): Reader of the installed version.
        probe (ModeProbe): Probe of the terminal, which tells whether the help is plain.
        telemetry (Telemetry): The opt-in telemetry, which counts each command.
        logger (Logger): Logger of the command.
    """

    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        probe: Optional[ModeProbe] = None,
        telemetry: Optional[Telemetry] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            probe (Optional[ModeProbe]): Probe of the terminal, a default one when ``None``.
            telemetry (Optional[Telemetry]): The telemetry, a default one for this version when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()
        self.probe = probe or ModeProbe()
        self.telemetry = telemetry or Telemetry(version=self.version)

    ############################
    # Internal Helpers Methods #
    ############################

    def _root(
        self,
        ctx: typer.Context,
        version: Annotated[bool, typer.Option("--version", help=HscaffoldCommand.VERSION_HELP, is_eager=True)] = False,
    ) -> None:
        """Run the root callback, which marks a scheduled run, handles ``--version`` then counts the command.

        Args:
            ctx (typer.Context): Context of the invocation.
            version (bool): Whether ``--version`` was given.
        """
        ScheduledMark().apply()
        self.logger.debug("Root callback, version flag %s.", version)
        self.version.show(self.NAME, version, ctx.exit)
        self.telemetry.record_command(ctx.invoked_subcommand)

    ############################
    # Publicly Exposed Methods #
    ############################

    def application(self) -> typer.Typer:
        """Build the Typer application.

        Returns:
            typer.Typer: The application, with the upgrade, uninstall, doctor, whoami, init, interview and adopt
            commands,
            the rule group, the hook command, the git-hook command, the status-line command, the credentials
            group, the spec group, the ticket group, the board group, the claim group, the telemetry group, the qa
            group, the workflow group, the pack group, the mcp group, the own group and the company group.

        Notes:
            - In plain mode the help and the usage errors are Click's plain text (``ModeProbe.help_markup``).
        """
        app = typer.Typer(
            name=self.NAME,
            help=self.HELP,
            add_completion=False,
            no_args_is_help=True,
            pretty_exceptions_show_locals=False,
            rich_markup_mode=self.probe.help_markup(),
        )
        app.callback(invoke_without_command=True, help=self.HELP)(self._root)
        UpgradeCommand(version=self.version).register(app)
        UninstallCommand().register(app)
        OwnCommand().register(app)
        DoctorCommand(version=self.version).register(app)
        WhoamiCommand().register(app)
        InitCommand(version=self.version).register(app)
        InterviewCommand(version=self.version).register(app)
        AdoptCommand().register(app)
        RuleCommand().register(app)
        CredentialsCommand().register(app)
        HookCommand().register(app)
        GitHookCommand().register(app)
        StatusLineCommand().register(app)
        SpecCommand(version=self.version).register(app)
        TicketCommand().register(app)
        BoardCommand().register(app)
        ClaimCommand().register(app)
        TelemetryCommand(self.telemetry).register(app)
        QaCommand().register(app)
        WorkflowCommand().register(app)
        PackCommand().register(app)
        McpCommand(version=self.version).register(app)
        CompanyCommand().register(app)
        self.logger.debug("Built the %s application.", self.NAME)
        return app

    @staticmethod
    def main() -> None:
        """Run the command line, as the console script does.

        Notes:
            - A static method, because the console script needs a callable and nothing sits at module level, and
              no method is a class method (D37).
            - Logs go to stderr at ``HSCAFFOLD_LOG_LEVEL``, so stdout keeps only the command's own output.
            - Every command runs through ``Telemetry.guard``, which queues its event and delivers the previous ones
              when the project opted in, and which calls ``ErrorReport.guard``.
            - The process exits with the code of ``ErrorReport.guard``: 0 on success, 1 on an ``SE`` exception,
              2 on a usage error.
        """
        mask = SecretMask()
        LogSetup(mask=mask).configure()
        command = HscaffoldCommand()
        command.logger.debug("Starting %s.", command.NAME)
        sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))
