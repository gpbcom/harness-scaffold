from __future__ import annotations

# Standard library imports
import signal
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Type

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.step.factory.factory import AdoptStepFactory
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep
from hscaffold.module.adoption.ticket.carry.factory.factory import TicketCarryFactory


class AdoptFlow:
    """The flow of ``hscaffold adopt``: the managed check, the steps in order and the question after the scan.

    Attributes:
        QUESTION (ClassVar[str]): The question asked after the scan.
        ANSWER_FROM (ClassVar[str]): The option that answers the question without a terminal.
        CANCELLED_LINE (ClassVar[str]): The line written when the person presses Ctrl+C.
        UNCHANGED_LINE (ClassVar[str]): The line written first when an adopted project is left unchanged.
        MANAGED_LINE (ClassVar[str]): The line written when the project is managed already.
        NO_STEP_LINE (ClassVar[str]): The line written when no step follows the scan.
        CONFIG_FILE (ClassVar[str]): The configuration file that marks a managed project.
        folder (Path): The project folder, resolved.
        scan_only (bool): Whether to stop after the scan.
        registry (Registry): The registry of packs and adapters the steps read.
        steps (AdoptStepRegistry): The registry of the steps.
        console (TerminalConsole): The console to write and read through.
        import_from (Optional[ImportSource]): The tool whose project is imported, ``None`` for no import.
        options (AdoptOptions): The values of ``--yes`` and ``--dry-run``, given to every step.
        tickets (bool): Whether ``--tickets`` was given.
        logger (Logger): The logger of the flow.

    Notes:
        - It is no ``Runnable``: its public method is ``adopt``, awaited by the one ``asyncio.run`` of the command.
        - It holds every branch, so that the command class holds none.
        - Nothing is written by the flow: the steps after the scan, or the carry-over, are the ones that would write.
        - With ``--tickets``, only the carry-over of the open tickets runs, whatever else was given.
        - **Ctrl+C raises ``KeyboardInterrupt`` where the flow stands**, as ``asyncio.run`` would only cancel the
          main task, which a question waiting for its answer never notices.
    """

    QUESTION: ClassVar[str] = "continue to the extraction?"
    ANSWER_FROM: ClassVar[str] = "--scan-only"
    CANCELLED_LINE: ClassVar[str] = "Adoption cancelled. Nothing was written."
    UNCHANGED_LINE: ClassVar[str] = "Nothing to change. The project is already adopted."
    MANAGED_LINE: ClassVar[str] = (
        'This project is already managed. Run "hscaffold upgrade" to update it, or "hscaffold doctor" to check it.'
    )
    NO_STEP_LINE: ClassVar[str] = "The extraction of the rules is not built yet. Nothing was written."
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        folder: Optional[Path] = None,
        scan_only: bool = False,
        registry: Optional[Registry] = None,
        steps: Optional[AdoptStepRegistry] = None,
        console: Optional[TerminalConsole] = None,
        import_from: Optional[ImportSource] = None,
        assume_yes: bool = False,
        dry_run: bool = False,
        tickets: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            folder (Optional[Path]): The project folder, the current folder when ``None``.
            scan_only (bool): Whether to stop after the scan.
            registry (Optional[Registry]): The registry, one of language packs and Git host adapters when ``None``.
            steps (Optional[AdoptStepRegistry]): The steps, the default registry when ``None``.
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            import_from (Optional[ImportSource]): The tool whose project is imported, ``None`` for no import.
            assume_yes (bool): Whether ``--yes`` was given.
            dry_run (bool): Whether ``--dry-run`` was given.
            tickets (bool): Whether ``--tickets`` was given.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = (folder if folder is not None else Path.cwd()).resolve()
        self.scan_only = scan_only
        self.registry = registry if registry else Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
        self.steps = steps if steps else AdoptStepRegistry()
        self.console = console if console else TerminalConsole()
        self.import_from = import_from
        self.options = AdoptOptions(assume_yes=assume_yes, dry_run=dry_run)
        self.tickets = tickets
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keep_interrupt(self) -> None:
        """Make Ctrl+C raise ``KeyboardInterrupt`` again, in place of the handler of ``asyncio.run``."""
        try:
            signal.signal(signal.SIGINT, signal.default_int_handler)
        except ValueError as error:
            self.logger.debug("Ctrl+C keeps its handler outside the main thread: %s.", type(error).__name__)
            return
        self.logger.debug("Ctrl+C raises KeyboardInterrupt during the adoption.")

    def _is_managed(self) -> bool:
        """Tell whether the folder holds ``harness.yaml`` or the manifest.

        Returns:
            bool: ``True`` when the project is managed already.
        """
        config = self.folder / self.CONFIG_FILE
        manifest = self.folder / ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME
        managed = config.is_file() or manifest.is_file()
        self.logger.debug("The project is %s.", "managed" if managed else "not managed")
        return managed

    def _wants_to_go_on(self) -> bool:
        """Decide whether the steps after the scan run.

        Returns:
            bool: ``False`` only when the person answers no.
        """
        if not self.console.probe.is_interactive():
            self.logger.debug("The terminal is not interactive: going on without a question.")
            return True
        answer = ConfirmPrompt(self.console, self.QUESTION, self.ANSWER_FROM).ask()
        self.logger.info("The question was answered.")
        return answer != ConfirmAnswer.NO

    async def _run_step(self, step_class: Type[AdoptStep], state: AdoptState) -> ExitCode:
        """Build one step through its factory and run it.

        Args:
            step_class (Type[AdoptStep]): The step to run.
            state (AdoptState): The state the steps share.

        Returns:
            ExitCode: The exit code of the step.
        """
        step = AdoptStepFactory(step_class, state, self.console, self.registry, self.options).create()
        await step.execute()
        self.logger.debug("The step %s ended with %s.", step_class.__name__, step.exit_code)
        return step.exit_code

    async def _carry_tickets(self) -> ExitCode:
        """Carry the open tickets of another harness over, with no step of the adoption.

        Returns:
            ExitCode: The exit code of the carry-over.
        """
        carry = TicketCarryFactory(self.folder, self.options, self.console).create()
        await carry.execute()
        self.logger.debug("The carry-over of the tickets ended with %s.", carry.exit_code)
        return carry.exit_code

    async def _import_managed(self) -> ExitCode:
        """Run only the importer step on a managed project, or write the managed line when there is none.

        Returns:
            ExitCode: The exit code of the importer step, or ``SUCCESS`` when no step imports.
        """
        for step_class in self.steps.steps():
            if step_class.STAGE == AdoptStage.IMPORTER:
                self.logger.debug("The project is managed: only %s runs.", step_class.__name__)
                state = AdoptState(root=self.folder, import_from=self.import_from)
                return await self._run_step(step_class, state)
        self.logger.debug("The project is managed and no step imports.")
        self.console.line(LineKind.INFORMATION, self.MANAGED_LINE)
        return ExitCode.SUCCESS

    async def _adopt(self) -> ExitCode:
        """Run the steps in order, with the decisions after the scan.

        Returns:
            ExitCode: The exit code of the flow.
        """
        state = AdoptState(root=self.folder, import_from=self.import_from)
        classes: List[Type[AdoptStep]] = self.steps.steps()
        for index, step_class in enumerate(classes):
            code = await self._run_step(step_class, state)
            if code != ExitCode.SUCCESS:
                self.logger.warning("The step %s stopped the flow.", step_class.__name__)
                return code
            if step_class.STAGE != AdoptStage.SCAN:
                continue
            if self.scan_only:
                self.logger.info("Scan only: the flow ends after the scan.")
                return ExitCode.SUCCESS
            if index == len(classes) - 1:
                self.console.line(LineKind.INFORMATION, self.NO_STEP_LINE)
                return ExitCode.SUCCESS
            if not self._wants_to_go_on():
                self.logger.info("The person stopped after the scan.")
                return ExitCode.SUCCESS
        return ExitCode.SUCCESS

    ############################
    # Publicly Exposed Methods #
    ############################

    async def adopt(self) -> ExitCode:
        """Adopt the project, or only carry its open tickets over when ``--tickets`` was given.

        Returns:
            ExitCode: ``SUCCESS``, the exit code of a step or of the carry-over that failed, or ``CANCELLED``.

        Notes:
            - Without ``--tickets``: the managed check, the scan, the question, then the steps that follow.
            - The exceptions of the steps and of the carry-over pass unchanged.
        """
        self._keep_interrupt()
        try:
            if self.tickets:
                return await self._carry_tickets()
            if self._is_managed():
                if self.import_from is None:
                    self.console.line(LineKind.INFORMATION, self.UNCHANGED_LINE)
                    self.console.line(LineKind.INFORMATION, self.MANAGED_LINE)
                    return ExitCode.SUCCESS
                return await self._import_managed()
            return await self._adopt()
        except KeyboardInterrupt:
            self.logger.warning("The adoption was cancelled.")
            self.console.line(LineKind.INFORMATION, self.CANCELLED_LINE)
            return ExitCode.CANCELLED
