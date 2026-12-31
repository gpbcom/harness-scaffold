from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.check.folder.folder import FolderCheck
from hscaffold.module.setup.check.machine.machine import MachineCheck
from hscaffold.module.setup.exception import SESetupNoTerminalError
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers
from hscaffold.module.setup.wizard.exception import SESetupConfigurationIncompleteError
from hscaffold.module.setup.wizard.step.ai.tool import AiToolStep
from hscaffold.module.setup.wizard.step.company.company import CompanyStep
from hscaffold.module.setup.wizard.step.host.host import GitHostStep
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from hscaffold.module.setup.wizard.step.management.management import ManagementToolStep
from hscaffold.module.setup.wizard.step.module.module import ModuleStep
from hscaffold.module.setup.wizard.step.project.project import ProjectStep
from hscaffold.module.spec.capture.driver.driver import CaptureDriver


class SetupWizard:
    """The flow of ``hscaffold init``, from the welcome screen to the configuration its answers make.

    Attributes:
        CANCELLED_LINE (ClassVar[str]): The line written when the person presses Ctrl+C.
        TITLE (ClassVar[str]): The title of the setup.
        START_LINE (ClassVar[str]): The line that asks the person to start.
        folder (Path): The project folder.
        version (str): The version shown on the welcome screen.
        registry (Registry): The registry the steps read.
        console (TerminalConsole): The console to write and read through.
        environment (Mapping[str, str]): The environment the machine check and the language step read.
        built_modules (Optional[Sequence[str]]): The modules this version builds, for the modules step.
        answers (WizardAnswers): The answers held in memory, empty until ``init`` has run.
        availability (Dict[str, ToolAvailability]): Whether each AI tool is installed, by adapter ID, empty until
            ``init`` has probed them.
        company (CompanyStep): The question about the company's shared configuration.
        logger (Logger): The logger of the wizard.

    Notes:
        - It writes no file: the summary and ``harness.yaml`` come later.
        - It is no ``Runnable``: its public method is ``init``.
        - Every AI tool is probed at once, before the first step, and the AI tools step reads the answers.
        - The welcome screen (S-F1-01) is the title, the machine check, the folder check and the wait for Enter.
        - No value of an answer is logged.
        - The company question has no number: it is asked after the five numbered steps, before the summary.
    """

    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."
    TITLE: ClassVar[str] = "Harness-Scaffold project setup"
    START_LINE: ClassVar[str] = "Press Enter to start, Ctrl+C to cancel."

    def __init__(
        self,
        folder: Optional[Path] = None,
        version: str = "",
        registry: Optional[Registry] = None,
        console: Optional[TerminalConsole] = None,
        environment: Optional[Mapping[str, str]] = None,
        built_modules: Optional[Sequence[str]] = None,
        company: Optional[CompanyStep] = None,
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
            company (Optional[CompanyStep]): The company question, one on the console and folder when ``None``.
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
        self.company = company if company else CompanyStep(self.console, self.folder)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _missing_keys(self, answers: WizardAnswers) -> List[str]:
        """List the required sections the answers lack.

        Args:
            answers (WizardAnswers): The answers of the wizard.

        Returns:
            List[str]: The missing keys, in ``WizardAnswers.INTERVIEW_KEYS`` spelling and order.
        """
        held: Dict[str, bool] = {
            "project": answers.project is not None,
            "git": answers.git is not None,
            "project-management": answers.project_management is not None,
        }
        missing = [key for key in WizardAnswers.INTERVIEW_KEYS if key in held and not held[key]]
        self.logger.debug("Checked the required sections, %d missing.", len(missing))
        return missing

    def _write_result(self, result: CheckResult) -> None:
        """Write one result as a line of its kind.

        Args:
            result (CheckResult): The result.
        """
        match result.status:
            case CheckStatus.OK:
                kind = LineKind.DONE
            case CheckStatus.WARN:
                kind = LineKind.WARNING
            case CheckStatus.FAIL:
                kind = LineKind.FAILED
        self.logger.debug("Writing the %s line of %s.", kind.value, result.name)
        self.console.line(kind, f"{result.status.value} {result.name}: {result.detail}")

    async def _welcome(self) -> None:
        """Show the welcome screen, run the machine check and check the folder.

        Raises:
            SESetupGitMissingError: If Git is missing.
            SESetupFolderUnwritableError: If the folder is not writable.
            SESetupFolderAlreadySetUpError: If the folder holds a finished setup.
            SESetupFolderHoldsProjectError: If the folder holds a project.

        Notes:
            - A default capture driver that cannot be loaded is a warning line naming the extra to install, written
              after the folder check: only a project with a graphical interface needs it, so the setup goes on.
        """
        machine = MachineCheck(self.folder, self.console.probe, self.environment)
        results = await machine.check()
        self.show_welcome(results)
        machine.require(results)
        self.show_folder(FolderCheck().check(self.folder))
        problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT)
        if problem is not None:
            self.logger.warning("The capture driver %s cannot be used.", CaptureDriver.DEFAULT)
            self.console.line(
                LineKind.WARNING, f"warn capture: {problem} Needed only for a project with a graphical interface."
            )
        self.wait()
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
        """Probe the AI tools, read the interview answers, run the six steps in order, then ask for the company."""
        ai_step = AiToolStep(self.console, self.registry)
        await self._probe(ai_step)
        answers = InterviewAnswers().read(self.folder)
        answers = ProjectStep(self.console, self.folder).answer(answers)
        answers = LanguageStep(self.console, self.registry, environment=self.environment).answer(answers)
        answers = GitHostStep(self.console, self.registry).answer(answers)
        answers = ManagementToolStep(self.console, self.registry).answer(answers)
        answers = ai_step.answer(answers)
        answers = ModuleStep(self.console, self.built_modules).answer(answers)
        answers = await self.company.choose(answers)
        self.answers = answers
        self.logger.info("The wizard collected its answers.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def show_welcome(self, results: Sequence[CheckResult]) -> None:
        """Write the header, the introduction and the machine check.

        Args:
            results (Sequence[CheckResult]): The results of the machine check.
        """
        self.logger.debug("Showing the welcome screen with %d results.", len(results))
        self.console.header(f"hscaffold {self.version}", self.TITLE)
        self.console.write("Set up the harness and the skeleton of a new project.")
        self.console.write("Nothing is written until you confirm the summary.")
        self.console.write("Machine check")
        for result in results:
            self._write_result(result)

    def show_folder(self, result: CheckResult) -> None:
        """Write the folder check.

        Args:
            result (CheckResult): The result of the folder check.
        """
        self.logger.debug("Showing the folder check.")
        self.console.write("Folder check")
        self._write_result(result)

    def wait(self) -> None:
        """Write the start line and read one line."""
        self.logger.debug("Waiting for Enter.")
        self.console.write(self.START_LINE)
        self.console.read("")

    def build_config(self, answers: WizardAnswers) -> HarnessConfig:
        """Turn answers into the configuration the summary shows and harness.yaml saves.

        Args:
            answers (WizardAnswers): The answers of the wizard.

        Returns:
            HarnessConfig: The configuration, the default modules when none were answered.

        Raises:
            SESetupConfigurationIncompleteError: If the project, git or project-management section is missing.
        """
        missing = self._missing_keys(answers)
        if missing:
            self.logger.error("The answers lack %d required sections.", len(missing))
            raise SESetupConfigurationIncompleteError(
                f"The answers lack: {', '.join(missing)}.",
                "Answer every step of the wizard, then confirm the summary.",
            )
        languages = [choice.to_config() for choice in answers.languages]
        self.logger.debug(
            "Building a configuration of %d languages and %d AI tools.", len(languages), len(answers.ai_tools)
        )
        return HarnessConfig.model_validate(
            {
                "project": answers.project,
                "languages": languages,
                "git": answers.git,
                "project-management": answers.project_management,
                "ai-tools": list(answers.ai_tools),
                "modules": answers.modules if answers.modules is not None else ModulesConfig(),
                "extends": answers.extends,
            }
        )

    async def init(self) -> ExitCode:
        """Run the setup wizard up to the company question.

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
            self.company.undo()
            self.console.write(self.CANCELLED_LINE)
            return ExitCode.CANCELLED
        return ExitCode.SUCCESS
