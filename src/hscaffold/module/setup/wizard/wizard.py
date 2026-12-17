from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.check.folder.folder import FolderCheck
from hscaffold.module.setup.check.machine.machine import MachineCheck
from hscaffold.module.setup.exception import SESetupNoTerminalError
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers
from hscaffold.module.setup.wizard.step.ai.tool import AiToolStep
from hscaffold.module.setup.wizard.step.host.host import GitHostStep
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from hscaffold.module.setup.wizard.step.management.management import ManagementToolStep
from hscaffold.module.setup.wizard.step.module.module import ModuleStep
from hscaffold.module.setup.wizard.step.project.project import ProjectStep
from hscaffold.module.setup.wizard.welcome.screen import WelcomeScreen


class SetupWizard:
    """The flow of ``hscaffold init``, from the welcome screen to the modules step.

    Attributes:
        CANCELLED_LINE (ClassVar[str]): The line written when the person presses Ctrl+C.
        folder (Path): The project folder.
        version (str): The version shown on the welcome screen.
        registry (Registry): The registry the steps read.
        console (TerminalConsole): The console to write and read through.
        environment (Mapping[str, str]): The environment the machine check and the language step read.
        built_modules (Optional[Sequence[str]]): The modules this version builds, for the modules step.
        answers (WizardAnswers): The answers held in memory, empty until ``init`` has run.
        availability (Dict[str, ToolAvailability]): Whether each AI tool is installed, by adapter ID, empty until
            ``init`` has probed them.
        logger (Logger): The logger of the wizard.

    Notes:
        - It writes no file: the summary and ``harness.yaml`` come later.
        - It is no ``Runnable``: its public method is ``init``.
        - Every AI tool is probed at once, before the first step, and the AI tools step reads the answers.
    """

    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."

    def __init__(
        self,
        folder: Optional[Path] = None,
        version: str = "",
        registry: Optional[Registry] = None,
        console: Optional[TerminalConsole] = None,
        environment: Optional[Mapping[str, str]] = None,
        built_modules: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the wizard.

        Args:
            folder (Optional[Path]): The project folder, the current folder when ``None``.
            version (str): The version shown on the welcome screen.
            registry (Optional[Registry]): The registry, a default one when ``None``.
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            environment (Optional[Mapping[str, str]]): The environment, the process one when ``None``.
            built_modules (Optional[Sequence[str]]): The modules this version builds.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder if folder is not None else Path.cwd()
        self.version = version
        self.registry = registry if registry is not None else Registry()
        self.console = console if console is not None else TerminalConsole()
        self.environment: Mapping[str, str] = environment if environment is not None else os.environ
        self.built_modules = built_modules
        self.answers = WizardAnswers()
        self.availability: Dict[str, ToolAvailability] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _welcome(self) -> None:
        """Show the welcome screen, run the machine check and check the folder.

        Raises:
            SESetupGitMissingError: If Git is missing.
            SESetupFolderUnwritableError: If the folder is not writable.
            SESetupFolderAlreadySetUpError: If the folder holds a finished setup.
            SESetupFolderHoldsProjectError: If the folder holds a project.
        """
        screen = WelcomeScreen(self.console)
        machine = MachineCheck(self.folder, self.console.probe, self.environment)
        results = await machine.check()
        screen.show(self.version, results)
        machine.require(results)
        screen.show_folder(FolderCheck().check(self.folder))
        screen.wait()
        self.logger.debug("The welcome screen is done.")

    async def _probe(self, step: AiToolStep) -> None:
        """Probe every AI tool of the step at once, and hand the answers to the step.

        Args:
            step (AiToolStep): The AI tools step, whose adapters are probed.
        """
        adapters = step.adapters()
        found = await asyncio.gather(*(adapter.check_available() for adapter in adapters))
        self.availability = {adapter.ID: availability for adapter, availability in zip(adapters, found, strict=True)}
        step.availability = dict(self.availability)
        self.logger.debug("Probed %d AI tools.", len(adapters))

    async def _steps(self) -> None:
        """Probe the AI tools, read the interview answers, then run the six steps in order."""
        ai_step = AiToolStep(self.console, self.registry)
        await self._probe(ai_step)
        answers = InterviewAnswers().read(self.folder)
        answers = ProjectStep(self.console, self.folder).answer(answers)
        answers = LanguageStep(self.console, self.registry, environment=self.environment).answer(answers)
        answers = GitHostStep(self.console, self.registry).answer(answers)
        answers = ManagementToolStep(self.console, self.registry).answer(answers)
        answers = ai_step.answer(answers)
        answers = ModuleStep(self.console, self.built_modules).answer(answers)
        self.answers = answers
        self.logger.info("The wizard collected its answers.")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def init(self) -> ExitCode:
        """Run the setup wizard up to the modules step.

        Returns:
            ExitCode: ``SUCCESS`` when every step is answered, ``CANCELLED`` on Ctrl+C.

        Raises:
            SESetupNoTerminalError: If there is no terminal to ask on.
        """
        try:
            if not self.console.probe.is_interactive():
                self.logger.error("No terminal found to ask the questions on.")
                raise SESetupNoTerminalError(
                    "No terminal found to ask the questions on.",
                    "Run `hscaffold init` in an interactive terminal.",
                )
            await self._welcome()
            await self._steps()
        except KeyboardInterrupt:
            self.logger.warning("The setup was cancelled.")
            self.console.write(self.CANCELLED_LINE)
            return ExitCode.CANCELLED
        return ExitCode.SUCCESS
