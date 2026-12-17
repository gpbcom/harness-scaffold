from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.core.config.project.exception import SEInvalidProjectConfigException
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.step import WizardStep


class ProjectStep(WizardStep):
    """Step 1 of the wizard: the name and the one-line description of the project.

    Attributes:
        NUMBER (int): The number of the step, 1.
        TITLE (str): The title of the step, ``Project``.
        KEY (str): The ``harness.yaml`` section the step answers, ``project``.
        folder (Path): The folder of the setup, whose name is the default project name.
        logger (Logger): The logger of the step.
    """

    NUMBER = 1
    TITLE = "Project"
    KEY = "project"

    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            folder (Path): The folder of the setup.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ask_name(self) -> str:
        """Ask the name until the model accepts it.

        Returns:
            str: The name, stripped.
        """
        while True:
            typed = TextPrompt(self.console, "Project name", "project.name", default=self.folder.name).ask()
            try:
                name = ProjectConfig(name=typed).name
            except SEInvalidProjectConfigException as error:
                self.logger.debug("The project name was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")
                continue
            self.logger.debug("The project name was accepted.")
            return name

    def _ask_project(self, name: str) -> ProjectConfig:
        """Ask the description until the model accepts it.

        Args:
            name (str): The name already accepted.

        Returns:
            ProjectConfig: The section, with no description when the line was empty.
        """
        while True:
            typed = TextPrompt(self.console, "One-line description", "project.description", default="").ask()
            try:
                project = ProjectConfig(name=name, description=typed.strip() or None)
            except SEInvalidProjectConfigException as error:
                self.logger.debug("The project description was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")
                continue
            self.logger.debug("The project description was accepted.")
            return project

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the name and the description.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with the project set.
        """
        project = self._ask_project(self._ask_name())
        self.logger.info("The project section was answered.")
        return answers.model_copy(update={"project": project})

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the project in words.

        Args:
            answers (WizardAnswers): The answers, with the project set.

        Returns:
            str: The name, then `` - `` and the description when there is one.
        """
        project = answers.project
        self.logger.debug("Showing the project section.")
        if project is None:
            return ""
        return f"{project.name} - {project.description}" if project.description else project.name
