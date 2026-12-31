from __future__ import annotations

# Standard library imports
import os
import signal
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.summary.enums import SummaryChoice, SummaryStep
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.replay.replay import SetupReplay
from hscaffold.module.setup.init.resume.resume import SetupResume
from hscaffold.module.setup.init.summary.summary import SummaryFlow
from hscaffold.module.setup.wizard.step.ai.tool import AiToolStep
from hscaffold.module.setup.wizard.step.host.host import GitHostStep
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from hscaffold.module.setup.wizard.step.management.management import ManagementToolStep
from hscaffold.module.setup.wizard.step.module.module import ModuleStep
from hscaffold.module.setup.wizard.step.project.project import ProjectStep
from hscaffold.module.setup.wizard.step.step import WizardStep
from hscaffold.module.setup.wizard.wizard import SetupWizard


class InitFlow:
    """The start of ``hscaffold init``: the resume of a stopped setup, the interactive setup, or the replay of a file.

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screens.
        CANCELLED_LINE (ClassVar[str]): The line written when the person presses Ctrl+C before the answer.
        folder (Path): The project folder, as given.
        config_path (Optional[Path]): The ``--config`` file, ``None`` for the wizard.
        version (str): The engine version.
        roots (ScopeRoots): The project folder, resolved, and the home folder.
        registry (Registry): The registry the steps and the replay read.
        console (TerminalConsole): The console to write and read through.
        environment (Mapping[str, str]): The environment the steps read.
        built_modules (Optional[Sequence[str]]): The modules this version builds.
        clock (Callable[[], float]): Gives the time in seconds.
        wizard (SetupWizard): The wizard, up to the company question.
        summary (SummaryFlow): The summary, its question and the save of ``harness.yaml``.
        created (List[Path]): The folders this flow created, outermost first.
        logger (Logger): The logger of the flow.

    Notes:
        - Nothing is written before the summary is confirmed (BR-F1-01).
        - A company configuration is installed before the summary, so a setup that is not confirmed removes it.
        - It is no ``Runnable``: its public method is ``launch``, awaited by the one ``asyncio.run`` of the command.
        - It holds every branch, so that the command class holds none.
        - **Ctrl+C raises ``KeyboardInterrupt`` where the setup stands**, as before ``asyncio.run``: the handler
          ``asyncio.run`` installs would only cancel the main task, which a question waiting for its answer and the
          steps that write files never notice.
    """

    COMMAND: ClassVar[str] = "init"
    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."

    def __init__(
        self,
        folder: Optional[Path] = None,
        config_path: Optional[Path] = None,
        version: str = "",
        home: Optional[Path] = None,
        registry: Optional[Registry] = None,
        console: Optional[TerminalConsole] = None,
        environment: Optional[Mapping[str, str]] = None,
        built_modules: Optional[Sequence[str]] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            folder (Optional[Path]): The project folder, the current folder when ``None``.
            config_path (Optional[Path]): The configuration file to replay, ``None`` for the wizard.
            version (str): The engine version.
            home (Optional[Path]): The home folder, the person's one when ``None``.
            registry (Optional[Registry]): The registry, one with the Git host contract when ``None``.
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            environment (Optional[Mapping[str, str]]): The environment, the process one when ``None``.
            built_modules (Optional[Sequence[str]]): The modules this version builds.
            clock (Optional[Callable[[], float]]): The clock, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder if folder is not None else Path.cwd()
        self.config_path = config_path
        self.version = version
        self.roots = ScopeRoots(project=self.folder.resolve(), home=home if home else Path.home())
        self.registry = registry if registry else Registry([GitHostAdapter.CONTRACT])
        self.console = console if console else TerminalConsole()
        self.environment: Mapping[str, str] = environment if environment is not None else os.environ
        self.built_modules = built_modules
        self.clock: Callable[[], float] = clock if clock else time.monotonic
        self.wizard = SetupWizard(
            self.roots.project, version, self.registry, self.console, self.environment, self.built_modules
        )
        self.summary = SummaryFlow(self.console, PackSet(self.registry), AdapterLookup(self.registry))
        self.created: List[Path] = []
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
        self.logger.debug("Ctrl+C raises KeyboardInterrupt during the setup.")

    def _create_folder(self) -> None:
        """Create the project folder and its missing parents, and record them."""
        missing: List[Path] = []
        path = self.roots.project
        while not path.exists() and path != path.parent:
            missing.append(path)
            path = path.parent
        if not missing:
            return
        self.roots.project.mkdir(parents=True, exist_ok=True)
        self.created = list(reversed(missing))
        self.logger.info("Created %d missing folders.", len(missing))

    def _remove_created(self) -> None:
        """Remove the folders this flow created, deepest first, each only when empty."""
        for path in reversed(self.created):
            if path.is_dir() and not any(path.iterdir()):
                path.rmdir()
                self.logger.debug("Removed an empty folder created for the setup.")
        self.created = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def step(self, choice: SummaryStep) -> WizardStep:
        """Give the wizard step a summary step goes back to.

        Args:
            choice (SummaryStep): The step to edit.

        Returns:
            WizardStep: The step, built on the console of the flow.
        """
        self.logger.debug("Went back to the step %s.", choice.value)
        match choice:
            case SummaryStep.PROJECT:
                return ProjectStep(self.console, self.roots.project)
            case SummaryStep.LANGUAGES:
                return LanguageStep(self.console, self.registry, environment=self.environment)
            case SummaryStep.GIT:
                return GitHostStep(self.console, self.registry)
            case SummaryStep.PROJECT_MANAGEMENT:
                return ManagementToolStep(self.console, self.registry)
            case SummaryStep.AI_TOOLS:
                return AiToolStep(self.console, self.registry, self.wizard.availability)
            case SummaryStep.MODULES:
                return ModuleStep(self.console, self.built_modules)

    def confirm(self, answers: WizardAnswers) -> SummaryChoice:
        """Show the summary and ask, going back to one step on each edit.

        Args:
            answers (WizardAnswers): The answers of the wizard.

        Returns:
            SummaryChoice: ``YES`` once ``harness.yaml`` is written, or ``NO``.
        """
        while True:
            config = self.wizard.build_config(answers)
            summary = self.summary.summarise(config, self.roots.project)
            choice, edited = self.summary.confirm(summary, config)
            match choice:
                case SummaryChoice.EDIT:
                    if edited is None:
                        self.logger.warning("An edit named no step, the summary is shown again.")
                        continue
                    answers = self.step(edited).answer(answers)
                    self.logger.info("Edited one step, the summary is shown again.")
                case SummaryChoice.YES | SummaryChoice.NO:
                    self.logger.info("The summary was answered.")
                    return choice

    async def init(self) -> ExitCode:
        """Run the interactive setup: the wizard, the summary and its confirmation, then the generation.

        Returns:
            ExitCode: ``SUCCESS``, ``FAILURE`` when the verification found problems, or ``CANCELLED``.
        """
        code = await self.wizard.init()
        if code != ExitCode.SUCCESS:
            return code
        choice = SummaryChoice.NO
        try:
            self._create_folder()
            choice = self.confirm(self.wizard.answers)
        except KeyboardInterrupt:
            self.logger.warning("The setup was cancelled before the answer.")
            self.wizard.company.undo()
            self.console.line(LineKind.INFORMATION, self.CANCELLED_LINE)
            return ExitCode.CANCELLED
        finally:
            if choice != SummaryChoice.YES:
                self.wizard.company.undo()
                self._remove_created()
        if choice == SummaryChoice.NO:
            return ExitCode.SUCCESS
        generation = SetupGeneration(
            self.roots,
            engine_version=self.version if self.version else None,
            packs=self.summary.packs,
            lookup=self.summary.lookup,
            console=self.console,
            clock=self.clock,
        )
        try:
            result = await generation.generate()
        except KeyboardInterrupt:
            self.logger.warning("The generation was stopped.")
            self.console.line(LineKind.INFORMATION, SetupResume.STOPPED_LINE)
            return ExitCode.CANCELLED
        self.logger.info("The setup is generated.")
        return result

    async def launch(self) -> ExitCode:
        """Resume an interrupted setup, else start the whole setup, or the replay with a configuration file.

        Returns:
            ExitCode: The exit code of the resume, of the setup flow or of the replay.

        Notes:
            - An interrupted setup is resumed first, before any question and before the replay reads its file.
            - Without a configuration file, ``init`` runs the whole interactive setup, and a Ctrl+C there
              ends with exit code 130.
            - The exceptions of the resume, the flow and the replay pass unchanged.
        """
        self._keep_interrupt()
        engine_version = self.version if self.version else None
        code = await SetupResume(
            self.roots,
            engine_version=engine_version,
            config_given=self.config_path is not None,
            console=self.console,
            clock=self.clock,
        ).resume()
        if code is not None:
            self.logger.debug("Interrupted setup in %s: resumed.", self.folder)
            return code
        if self.config_path is None:
            self.logger.debug("No configuration file: starting the setup flow in %s.", self.folder)
            return await self.init()
        self.logger.debug("Configuration file %s: starting the replay in %s.", self.config_path, self.folder)
        replay = SetupReplay(
            self.folder,
            self.config_path,
            home=self.roots.home,
            registry=self.registry,
            console=self.console,
            engine_version=engine_version,
        )
        return await replay.replay()
