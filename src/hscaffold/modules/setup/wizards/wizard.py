from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Mapping, Optional, Sequence

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.ai_tools.ai_tool_step import AiToolStep
from hscaffold.modules.setup.exceptions import SESetupNoTerminalError
from hscaffold.modules.setup.folders.folder_check import FolderCheck
from hscaffold.modules.setup.git_hosts.git_host_step import GitHostStep
from hscaffold.modules.setup.interviews.interview_answers import InterviewAnswers
from hscaffold.modules.setup.languages.language_step import LanguageStep
from hscaffold.modules.setup.machines.machine_check import MachineCheck
from hscaffold.modules.setup.management_tools.management_tool_step import ManagementToolStep
from hscaffold.modules.setup.modules.module_step import ModuleStep
from hscaffold.modules.setup.projects.project_step import ProjectStep
from hscaffold.modules.setup.welcomes.welcome_screen import WelcomeScreen
from hscaffold.registry.registry import Registry
from hscaffold.terminal.consoles.console import TerminalConsole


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
        logger (Logger): The logger of the wizard.

    Notes:
        - It writes no file: the summary and ``harness.yaml`` come later.
        - It is no ``Runnable``: its public method is ``init``.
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
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _welcome(self) -> None:
        """Show the welcome screen, run the machine check and check the folder.

        Raises:
            SESetupGitMissingError: If Git is missing.
            SESetupFolderUnwritableError: If the folder is not writable.
            SESetupFolderAlreadySetUpError: If the folder holds a finished setup.
            SESetupFolderHoldsProjectError: If the folder holds a project.
        """
        screen = WelcomeScreen(self.console)
        machine = MachineCheck(self.folder, self.console.probe, self.environment)
        results = machine.check()
        screen.show(self.version, results)
        machine.require(results)
        screen.show_folder(FolderCheck().check(self.folder))
        screen.wait()
        self.logger.debug("The welcome screen is done.")

    def _steps(self) -> None:
        """Read the interview answers, then run the six steps in order."""
        answers = InterviewAnswers().read(self.folder)
        answers = ProjectStep(self.console, self.folder).answer(answers)
        answers = LanguageStep(self.console, self.registry, environment=self.environment).answer(answers)
        answers = GitHostStep(self.console, self.registry).answer(answers)
        answers = ManagementToolStep(self.console, self.registry).answer(answers)
        answers = AiToolStep(self.console, self.registry).answer(answers)
        answers = ModuleStep(self.console, self.built_modules).answer(answers)
        self.answers = answers
        self.logger.info("The wizard collected its answers.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def init(self) -> ExitCode:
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
            self._welcome()
            self._steps()
        except KeyboardInterrupt:
            self.logger.warning("The setup was cancelled.")
            self.console.write(self.CANCELLED_LINE)
            return ExitCode.CANCELLED
        return ExitCode.SUCCESS
