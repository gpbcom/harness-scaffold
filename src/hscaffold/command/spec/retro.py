from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, List, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.spec.coverage.coverage import SpecCoverage
from hscaffold.module.spec.coverage.drawing.drawing import SpecPageDrawing
from hscaffold.module.spec.coverage.finding.finding import SpecRetroFindings
from hscaffold.module.spec.gate.gate import SpecGate
from hscaffold.module.spec.inventory.inventory import SpecInventory


class RetroCommand(LifecycleCommand):
    """Command class of ``hscaffold spec retro``, which holds no logic and calls the retro-specification modules.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        INVENTORY_HELP (str): Help of ``spec retro inventory``.
        SKELETON_HELP (str): Help of ``spec retro skeleton``.
        NEW_HELP (str): Help of ``spec retro new``.
        CHECK_HELP (str): Help of ``spec retro check``.
        GATE_HELP (str): Help of ``spec retro gate``.
        FINDINGS_HELP (str): Help of ``spec retro findings``.
        FOLDER_HELP (str): Help of the ``--folder`` option.
        OWNER_HELP (str): Help of the optional ``--owner`` option.
        OWNER_REQUIRED_HELP (str): Help of the required ``--owner`` option.
        JSON_HELP (str): Help of the ``--json`` option.
        KIND_HELP (str): Help of the ``kind`` argument.
        TITLE_HELP (str): Help of the ``--title`` option.
        FACTS_HELP (str): Help of the ``--facts`` option.
        SUMMARY_HELP (str): Help of the ``--summary`` option.
        FILES_HELP (str): Help of the ``files`` argument.
        BASE_HELP (str): Help of the ``--base`` option.
        JOURNALS_HELP (str): Help of the ``journals`` argument.
        DATE_HELP (str): Help of the ``--date`` option.
        OUT_HELP (str): Help of the ``--out`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "retro"
    HELP: ClassVar[str] = "Specify existing code from the code: inventory, coverage, gate and findings."
    INVENTORY_HELP: ClassVar[str] = "List the routes, models, jobs and other items found in the source files."
    SKELETON_HELP: ClassVar[str] = "Write the coverage page of an owner, one empty row per inventory item."
    NEW_HELP: ClassVar[str] = "Create a specification page drawn from the code, with its next free ID."
    CHECK_HELP: ClassVar[str] = "Check that the coverage pages cover every item of the inventory."
    GATE_HELP: ClassVar[str] = "Gate the code a change adds: it needs a specification page."
    FINDINGS_HELP: ClassVar[str] = "Collect the findings of the journals of a retro-spec run into one page."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    OWNER_HELP: ClassVar[str] = "Capability that owns the code, F<n> or T<nn>, every owner when omitted."
    OWNER_REQUIRED_HELP: ClassVar[str] = "Capability that owns the code, F<n> or T<nn>."
    JSON_HELP: ClassVar[str] = "Print the inventory as JSON."
    KIND_HELP: ClassVar[str] = "Kind of the page: uc, fl, br, e, s, req, i, d or q."
    TITLE_HELP: ClassVar[str] = "Title of the page."
    FACTS_HELP: ClassVar[str] = "File of the facts the page is drawn from."
    SUMMARY_HELP: ClassVar[str] = "Print one summary line per owner."
    FILES_HELP: ClassVar[str] = "Files to gate, the files the change adds when omitted."
    BASE_HELP: ClassVar[str] = "Git reference the change is compared with."
    JOURNALS_HELP: ClassVar[str] = "JSON journals of the agents of the run."
    DATE_HELP: ClassVar[str] = "Date of the run page, YYYY-MM-DD, today when omitted."
    OUT_HELP: ClassVar[str] = "File to write the page to, the page of the date when omitted."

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
        """Give the method Typer runs for ``hscaffold spec retro``.

        Returns:
            Callable[..., None]: The bound ``check`` method.
        """
        return self.check

    def register(self, app: typer.Typer) -> None:
        """Add the ``retro`` group, with its six sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="inventory", help=self.INVENTORY_HELP)(self.inventory)
        group.command(name="skeleton", help=self.SKELETON_HELP)(self.skeleton)
        group.command(name="new", help=self.NEW_HELP)(self.new)
        group.command(name="check", help=self.CHECK_HELP)(self.check)
        group.command(name="gate", help=self.GATE_HELP)(self.gate)
        group.command(name="findings", help=self.FINDINGS_HELP)(self.findings)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def inventory(
        self,
        ctx: typer.Context,
        owner: Annotated[Optional[str], typer.Option("--owner", help=RetroCommand.OWNER_HELP)] = None,
        as_json: Annotated[bool, typer.Option("--json", help=RetroCommand.JSON_HELP)] = False,
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """List the items of the source files.

        Args:
            ctx (typer.Context): Context of the invocation.
            owner (Optional[str]): Capability to list, every owner when ``None``.
            as_json (bool): Whether to print JSON.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro inventory [--owner <owner>] [--json] [--folder <path>]``.
            - Exit codes: 0 on success.
            - Exit code 2 for an unknown owner, a missing ``harness.yaml`` or a usage error.
        """
        self.logger.debug("Spec retro inventory, owner %s, json %s, folder %s.", owner, as_json, folder)
        code = SpecInventory(self._roots(), folder).inventory(owner, as_json)
        self._leave(ctx, code)

    def skeleton(
        self,
        ctx: typer.Context,
        owner: Annotated[str, typer.Option("--owner", help=RetroCommand.OWNER_REQUIRED_HELP)],
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Write the coverage page of an owner.

        Args:
            ctx (typer.Context): Context of the invocation.
            owner (str): Capability whose coverage page is written.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro skeleton --owner <owner> [--folder <path>]``.
            - Exit codes: 0 on success.
            - Exit code 2 for a missing or unknown owner, or a missing ``harness.yaml``.
        """
        self.logger.debug("Spec retro skeleton, owner %s, folder %s.", owner, folder)
        code = SpecCoverage(self._roots(), folder).skeleton(owner)
        self._leave(ctx, code)

    def new(
        self,
        ctx: typer.Context,
        kind: Annotated[str, typer.Argument(help=RetroCommand.KIND_HELP)],
        title: Annotated[str, typer.Option("--title", help=RetroCommand.TITLE_HELP)],
        owner: Annotated[Optional[str], typer.Option("--owner", help=RetroCommand.OWNER_HELP)] = None,
        facts: Annotated[Optional[str], typer.Option("--facts", help=RetroCommand.FACTS_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Create one specification page drawn from the code.

        Args:
            ctx (typer.Context): Context of the invocation.
            kind (str): Kind of the page.
            title (str): Title of the page.
            owner (Optional[str]): Capability that owns the page.
            facts (Optional[str]): File of the facts the page is drawn from.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro new <kind> --title "<title>" [--owner <owner>] [--facts <file>]
              [--folder <path>]``, which prints ``<ID> <path>``.
            - Exit codes: 0 on success.
            - Exit code 1 for a failed write.
            - Exit code 2 for an unknown kind, a malformed owner or a usage error.
        """
        self.logger.debug("Spec retro new, kind %s, owner %s, facts %s, folder %s.", kind, owner, facts, folder)
        code = SpecPageDrawing(self._roots(), folder).new(kind, owner, title, facts)
        self._leave(ctx, code)

    def check(
        self,
        ctx: typer.Context,
        owner: Annotated[Optional[str], typer.Option("--owner", help=RetroCommand.OWNER_HELP)] = None,
        summary: Annotated[bool, typer.Option("--summary", help=RetroCommand.SUMMARY_HELP)] = False,
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Check the coverage pages.

        Args:
            ctx (typer.Context): Context of the invocation.
            owner (Optional[str]): Capability to check, every owner when ``None``.
            summary (bool): Whether to print one summary line per owner.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro check [--owner <owner>] [--summary] [--folder <path>]``, which prints
              nothing with no finding, else one ``FAIL`` line per finding.
            - Exit codes: 0 with no finding.
            - Exit code 1 with a finding.
            - Exit code 2 for an unknown owner or a check that could not run.
        """
        self.logger.debug("Spec retro check, owner %s, summary %s, folder %s.", owner, summary, folder)
        code = SpecCoverage(self._roots(), folder).check(owner, summary)
        self._leave(ctx, code)

    def gate(
        self,
        ctx: typer.Context,
        files: Annotated[Optional[List[str]], typer.Argument(help=RetroCommand.FILES_HELP)] = None,
        base: Annotated[Optional[str], typer.Option("--base", help=RetroCommand.BASE_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Gate the code a change adds.

        Args:
            ctx (typer.Context): Context of the invocation.
            files (Optional[List[str]]): Files to gate, the files the change adds when ``None``.
            base (Optional[str]): Git reference the change is compared with.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro gate [--base <ref>] [--folder <path>] [<file>...]``.
            - Exit codes: 0 with no finding.
            - Exit code 1 with code that has no specification.
            - Exit code 2 for an unknown base or a gate that could not run.
        """
        self.logger.debug("Spec retro gate, base %s, files %s, folder %s.", base, files, folder)
        code = asyncio.run(SpecGate(self._roots(), folder).gate(base, files))
        self._leave(ctx, code)

    def findings(
        self,
        ctx: typer.Context,
        journals: Annotated[List[str], typer.Argument(help=RetroCommand.JOURNALS_HELP)],
        date: Annotated[Optional[str], typer.Option("--date", help=RetroCommand.DATE_HELP)] = None,
        out: Annotated[Optional[str], typer.Option("--out", help=RetroCommand.OUT_HELP)] = None,
        folder: Annotated[Optional[str], typer.Option("--folder", help=RetroCommand.FOLDER_HELP)] = None,
    ) -> None:
        """Collect the findings of the journals of a run.

        Args:
            ctx (typer.Context): Context of the invocation.
            journals (List[str]): JSON journals of the agents of the run.
            date (Optional[str]): Date of the run page.
            out (Optional[str]): File to write the page to.
            folder (Optional[str]): Folder of the specifications, ``docs/specs`` when ``None``.

        Notes:
            - Usage: ``hscaffold spec retro findings <journal>... [--date <date>] [--out <file>] [--folder <path>]``.
            - Exit codes: 0 on success.
            - Exit code 1 for a failed write.
            - Exit code 2 for an unreadable journal, an invalid date or a usage error.
        """
        self.logger.debug("Spec retro findings, journals %s, date %s, out %s, folder %s.", journals, date, out, folder)
        code = SpecRetroFindings(self._roots(), folder).findings(journals, date, out)
        self._leave(ctx, code)
