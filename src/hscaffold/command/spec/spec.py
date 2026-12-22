from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.spec.change import SpecChangeCommand
from hscaffold.command.spec.generation.generate import SpecGenerateCommand
from hscaffold.command.spec.impact import SpecImpactCommand
from hscaffold.command.spec.mockups import SpecMockupsCommand
from hscaffold.command.spec.retro import RetroCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.folder.folder import SpecFolder
from hscaffold.module.spec.page.creation import SpecPageCreation


class SpecCommand(LifecycleCommand):
    """Command class of ``hscaffold spec``, which holds no logic and calls the specifications modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        INIT_HELP (str): Help of ``spec init``.
        NEW_HELP (str): Help of ``spec new``.
        CHECK_HELP (str): Help of ``spec check``.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        FORMAT_HELP (str): Help of the ``--format`` option.
        YES_HELP (str): Help of the ``--yes`` option.
        KIND_HELP (str): Help of the ``kind`` argument.
        OWNER_HELP (str): Help of the ``--owner`` option.
        TITLE_HELP (str): Help of the ``--title`` option.
        BATCH_HELP (str): Help of the ``--batch`` option.
        VARIANT_HELP (str): Help of the ``--variant`` option.
        version (PackageVersion): Reader of the installed version.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "spec"
    HELP: ClassVar[str] = "Create and check the specifications folder and its pages."
    INIT_HELP: ClassVar[str] = "Create the specifications folder from the templates."
    NEW_HELP: ClassVar[str] = "Create a specification page with its next free ID."
    CHECK_HELP: ClassVar[str] = "Check the specifications: sections, IDs, links, navigation and flowcharts."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    FORMAT_HELP: ClassVar[str] = "Format of the report: text, or json, which asks nothing."
    YES_HELP: ClassVar[str] = "Write without asking."
    KIND_HELP: ClassVar[str] = "Kind of the page: uc, fl, br, e, s, req, i, d or q."
    OWNER_HELP: ClassVar[str] = "Capability that owns the page, F<n> or T<nn>, none for d and q."
    TITLE_HELP: ClassVar[str] = "Title of the page."
    BATCH_HELP: ClassVar[str] = "JSON file with one object (kind, owner, title) per page."
    VARIANT_HELP: ClassVar[str] = "Variant of a screen page: list for a list view."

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
        """Give the method Typer runs for ``hscaffold spec``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def register(self, app: typer.Typer) -> None:
        """Add the ``spec`` group, with its sub-commands and its groups, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="init", help=self.INIT_HELP)(self.init)
        group.command(name="new", help=self.NEW_HELP)(self.new)
        group.command(name="check", help=self.CHECK_HELP)(self.check)
        SpecImpactCommand().register(group)
        RetroCommand().register(group)
        SpecMockupsCommand(version=self.version).register(group)
        SpecChangeCommand().register(group)
        SpecGenerateCommand().register(group)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def init(
        self,
        ctx: typer.Context,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCommand.FOLDER_HELP)] = None,
        assume_yes: Annotated[bool, typer.Option("--yes", help=SpecCommand.YES_HELP)] = False,
    ) -> None:
        """Create the specifications folder.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
            assume_yes (bool): Whether to write without asking.

        Notes:
            - Usage: ``hscaffold spec init [--folder <path>] [--yes]``.
            - Exit codes: 0 on success or when there is nothing to do.
            - Exit code 1 for a module that is off, a foreign file, a template error, a drifted file left unwritten
              or a failed write.
            - Exit code 2 for a missing or invalid ``harness.yaml``, an invalid folder or a usage error.
        """
        self.logger.debug("Spec init, folder %s, yes %s.", folder, assume_yes)
        code = SpecFolder(self._roots(), self.version.read(), folder, assume_yes).init()
        self._leave(ctx, code)

    def new(
        self,
        ctx: typer.Context,
        kind: Annotated[Optional[str], typer.Argument(help=SpecCommand.KIND_HELP)] = None,
        owner: Annotated[Optional[str], typer.Option("--owner", help=SpecCommand.OWNER_HELP)] = None,
        title: Annotated[Optional[str], typer.Option("--title", help=SpecCommand.TITLE_HELP)] = None,
        batch: Annotated[Optional[str], typer.Option("--batch", help=SpecCommand.BATCH_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCommand.FOLDER_HELP)] = None,
        variant: Annotated[Optional[str], typer.Option("--variant", help=SpecCommand.VARIANT_HELP)] = None,
    ) -> None:
        """Create one specification page, or the pages of a batch file.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (Optional[str]): Kind of the page.
            owner (Optional[str]): Capability that owns the page.
            title (Optional[str]): Title of the page.
            batch (Optional[str]): JSON file with one object per page.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
            variant (Optional[str]): Variant of a screen page, ``list`` for a list view.

        Notes:
            - Usage: ``hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>]
              [--variant list] [--folder <path>]``, which prints ``<ID> <path>`` per page.
            - Exit codes: 0 on success.
            - Exit code 2 for an unknown kind, a malformed owner or an owner with no folder, a missing title
              or a bad batch file.
            - Exit code 2 also for a screen with no graphical interface declared or an unknown variant.
            - Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.
        """
        self.logger.debug(
            "Spec new, kind %s, owner %s, batch %s, variant %s, folder %s.", kind, owner, batch, variant, folder
        )
        code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch, variant)
        self._leave(ctx, code)

    def check(
        self,
        ctx: typer.Context,
        folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCommand.FOLDER_HELP)] = None,
        report_format: Annotated[
            SpecReportFormat, typer.Option("--format", help=SpecCommand.FORMAT_HELP)
        ] = SpecReportFormat.TEXT,
    ) -> None:
        """Check the specifications folder.

        Args:
            ctx (typer.Context): Context of the invocation.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.
            report_format (SpecReportFormat): Format of the report, ``text`` or ``json``.

        Notes:
            - Usage: ``hscaffold spec check [--folder <path>] [--format text|json]``, which prints nothing with no
              finding, else one ``FAIL  <page>  line <line>  <check>  <message>`` line per finding.
            - With ``--format json`` it prints one object, ``{"findings": [...], "questions": []}``, and nothing
              else, and asks nothing.
            - In ``text`` the semantic checks ask their questions in a terminal, or print them as warnings when
              there is none.
            - **A question never changes the exit code.**
            - Exit codes: 0 with no breach.
            - Exit code 1 with a breach or a module that is off.
            - Exit code 2 when the check could not run: no ``harness.yaml``, no folder, an invalid folder or an
              unreadable page, or a format that is neither ``text`` nor ``json``.
        """
        self.logger.debug("Spec check, folder %s, format %s.", folder, report_format)
        code = SpecCheck(self._roots(), folder, report_format=report_format).check()
        self._leave(ctx, code)
