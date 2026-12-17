from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.git.exception import SEGitConfigSameBranches, SEInvalidGitConfigException
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.step import WizardStep


class GitHostStep(WizardStep):
    """Step 3 of the wizard: the Git host and the two branches.

    Attributes:
        NUMBER (int): The number of the step, 3.
        TITLE (str): The title of the step, ``Git host``.
        KEY (str): The ``harness.yaml`` section the step answers, ``git``.
        NOT_BUILT (ClassVar[str]): The mark of a host whose adapter is not installed.
        registry (Registry): The registry that tells which adapters are installed.
        logger (Logger): The logger of the step.
    """

    NUMBER = 3
    TITLE = "Git host"
    KEY = "git"
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"

    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            registry (Registry): The registry of the installed adapters.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.registry = registry
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ask_host(self) -> GitHost:
        """List the hosts, then ask which one.

        Returns:
            GitHost: The host chosen, built or not.
        """
        built = self.registry.names(RegistryKind.GIT_HOST)
        for host in GitHost:
            self.console.write(f"  {host.value}" if host.value in built else f"  {host.value} {self.NOT_BUILT}")
        typed = ChoicePrompt(
            self.console,
            "Which Git host?",
            "git.host",
            choices=[host.value for host in GitHost],
            default=next(iter(GitHost)).value,
        ).ask()
        chosen = GitHost(typed)
        if chosen.value not in built:
            self.logger.debug("The host chosen has no adapter yet.")
            self.console.line(LineKind.INFORMATION, "Its adapter and its CI file arrive in a later release.")
        return chosen

    def _ask_main(self, host: GitHost) -> str:
        """Ask the main branch until the model accepts it.

        Args:
            host (GitHost): The host chosen.

        Returns:
            str: The main branch.

        Notes:
            - A main branch equal to the default development branch is valid here: the two are compared later.
        """
        while True:
            typed = TextPrompt(self.console, "Main branch", "git.main-branch", default="main").ask()
            try:
                return GitConfig.model_validate({"host": host, "main-branch": typed}).main_branch
            except SEGitConfigSameBranches:
                self.logger.debug("The main branch is valid, the two are compared later.")
                return typed.strip()
            except SEInvalidGitConfigException as error:
                self.logger.debug("The main branch was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")

    def _ask_git(self, host: GitHost, main: str) -> GitConfig:
        """Ask the development branch until the model accepts the two branches.

        Args:
            host (GitHost): The host chosen.
            main (str): The main branch.

        Returns:
            GitConfig: The section.
        """
        while True:
            typed = TextPrompt(self.console, "Development branch", "git.development-branch", default="develop").ask()
            try:
                return GitConfig.model_validate({"host": host, "main-branch": main, "development-branch": typed})
            except SEInvalidGitConfigException as error:
                self.logger.debug("The development branch was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the host and the branches.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with the git section set.
        """
        host = self._ask_host()
        section = self._ask_git(host, self._ask_main(host))
        self.logger.info("The git section was answered.")
        return answers.model_copy(update={"git": section})

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the host and the branches in words.

        Args:
            answers (WizardAnswers): The answers, with the git section set.

        Returns:
            str: The host, then the main and development branches.
        """
        section = answers.git
        self.logger.debug("Showing the git section.")
        if section is None:
            return ""
        return f"{section.host.value} ({section.main_branch}, {section.development_branch})"
