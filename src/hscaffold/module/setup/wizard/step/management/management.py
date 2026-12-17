from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.core.config.pm.exception import SEInvalidProjectManagementConfigException
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.check.credential.credential import CredentialScan
from hscaffold.module.setup.wizard.step.step import WizardStep


class ManagementToolStep(WizardStep):
    """Step 3 of the wizard: the project-management tool, with its site and project key when it has them.

    Attributes:
        NUMBER (int): The number of the step, 3.
        TITLE (str): The title of the step, ``Project management``.
        KEY (str): The ``harness.yaml`` section the step answers, ``project-management``.
        DEFAULT_TOOLS (ClassVar[Dict[GitHost, ProjectManagementTool]]): The tool offered first for each host.
        PLAIN_TOOLS (ClassVar[Tuple[ProjectManagementTool, ...]]): The tools a plain Git remote can use.
        SITE_TOOLS (ClassVar[Tuple[ProjectManagementTool, ...]]): The tools that need a site and a project key.
        NOT_BUILT (ClassVar[str]): The mark of a tool whose adapter is not installed.
        TOKEN_REFUSED (ClassVar[str]): The line written when a token is typed as an answer.
        registry (Registry): The registry that tells which adapters are installed.
        credentials (CredentialScan): The scan that spots a typed token.
        logger (Logger): The logger of the step.

    Notes:
        - **A token is never asked for, never kept and never logged** (BR-F1-06).
    """

    NUMBER = 3
    TITLE = "Project management"
    KEY = "project-management"
    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {
        GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS,
        GitHost.GITLAB: ProjectManagementTool.GITLAB,
        GitHost.BITBUCKET: ProjectManagementTool.JIRA,
        GitHost.PLAIN: ProjectManagementTool.NONE,
    }
    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)
    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"
    TOKEN_REFUSED: ClassVar[str] = "Tokens are never saved to harness.yaml."

    def __init__(
        self,
        console: TerminalConsole,
        registry: Registry,
        credentials: Optional[CredentialScan] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            registry (Registry): The registry of the installed adapters.
            credentials (Optional[CredentialScan]): The credential scan, a default one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.registry = registry
        self.credentials = credentials if credentials else CredentialScan()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_built(self, tool: ProjectManagementTool, built: List[str]) -> bool:
        """Tell whether a tool can be used now.

        Args:
            tool (ProjectManagementTool): The tool.
            built (List[str]): The names of the installed adapters.

        Returns:
            bool: ``True`` for no tool, which needs no adapter, or for a tool with an adapter.
        """
        self.logger.debug("Checking whether a tool has an adapter.")
        match tool:
            case ProjectManagementTool.NONE:
                return True
            case _:
                return tool.value in built

    def _ask_tool(self, answers: WizardAnswers) -> ProjectManagementTool:
        """List the tools, then ask which one.

        Args:
            answers (WizardAnswers): The answers so far, whose Git host sets the choices and the default.

        Returns:
            ProjectManagementTool: The tool chosen, built or not.
        """
        host = answers.git.host if answers.git else None
        tools = list(self.PLAIN_TOOLS) if host == GitHost.PLAIN else list(ProjectManagementTool)
        default = self.DEFAULT_TOOLS[host] if host else ProjectManagementTool.GITHUB_PROJECTS
        built = self.registry.names(RegistryKind.PM_TOOL)
        self.logger.debug("Offering %d tools.", len(tools))
        for tool in tools:
            self.console.write(f"  {tool.value}" if self._is_built(tool, built) else f"  {tool.value} {self.NOT_BUILT}")
        typed = ChoicePrompt(
            self.console,
            "Which project-management tool?",
            "project-management.tool",
            choices=[tool.value for tool in tools],
            default=default.value,
        ).ask()
        return ProjectManagementTool(typed)

    def _ask_site(self, tool: ProjectManagementTool) -> str:
        """Ask the site until the model accepts it and it is no token.

        Args:
            tool (ProjectManagementTool): The tool chosen.

        Returns:
            str: The site.
        """
        while True:
            typed = TextPrompt(self.console, "Site address", "project-management.site").ask()
            if self.credentials.looks_like_token(typed):
                self.logger.debug("The site was refused as it looks like a token.")
                self.console.line(LineKind.WARNING, self.TOKEN_REFUSED)
                continue
            try:
                return ProjectManagementConfig(tool=tool, site=typed).site or typed
            except SEInvalidProjectManagementConfigException as error:
                self.logger.debug("The site was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")

    def _ask_project(self, tool: ProjectManagementTool, site: str) -> ProjectManagementConfig:
        """Ask the project key until the model accepts it and it is no token.

        Args:
            tool (ProjectManagementTool): The tool chosen.
            site (str): The site accepted.

        Returns:
            ProjectManagementConfig: The section.
        """
        while True:
            typed = TextPrompt(self.console, "Project key", "project-management.project").ask()
            if self.credentials.looks_like_token(typed):
                self.logger.debug("The project key was refused as it looks like a token.")
                self.console.line(LineKind.WARNING, self.TOKEN_REFUSED)
                continue
            try:
                return ProjectManagementConfig(tool=tool, site=site, project=typed)
            except SEInvalidProjectManagementConfigException as error:
                self.logger.debug("The project key was refused.")
                self.console.line(LineKind.WARNING, f"{error.cause} {error.action}")

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the tool, and its site and project key when it has them.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with the project-management section set.
        """
        tool = self._ask_tool(answers)
        if tool in self.SITE_TOOLS:
            config = self._ask_project(tool, self._ask_site(tool))
        else:
            config = ProjectManagementConfig(tool=tool)
        self.console.line(
            LineKind.INFORMATION,
            "Credentials are kept in the operating system's keyring, or read from environment variables, "
            "when the adapters first need them.",
        )
        self.logger.info("The project-management section was answered.")
        return answers.model_copy(update={"project_management": config})

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the tool in words.

        Args:
            answers (WizardAnswers): The answers, with the project-management section set.

        Returns:
            str: The tool, with its site and project when set.
        """
        config = answers.project_management
        self.logger.debug("Showing the project-management section.")
        if config is None:
            return ""
        parts = [config.tool.value] + [part for part in (config.site, config.project) if part]
        return " - ".join(parts)
