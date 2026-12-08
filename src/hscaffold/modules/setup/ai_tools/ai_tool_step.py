from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.ai_tools.enums import AiToolId, AiToolScope
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.exceptions import SESetupNoAiToolError
from hscaffold.modules.setup.steps.step import WizardStep
from hscaffold.registry.exceptions import SERegistryError
from hscaffold.registry.registry import Registry
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.choices.prompt_choice import ChoicePrompt
from hscaffold.terminal.prompts.choices.prompt_multiple_choice import MultipleChoicePrompt
from hscaffold.terminal.prompts.enums import ConfirmAnswer
from hscaffold.terminal.prompts.prompt_confirm import ConfirmPrompt
from hscaffold.terminal.themes.enums import LineKind


class AiToolStep(WizardStep):
    """The fourth step of the setup wizard: the AI coding tools and where their files go.

    Attributes:
        NUMBER (ClassVar[int]): The number of the step, 4.
        TITLE (ClassVar[str]): The title of the step.
        KEY (ClassVar[str]): The ``harness.yaml`` key the step answers, ``ai-tools``.
        STAYS_IN_PROJECT (ClassVar[str]): What stays in the project whatever the scope.
        registry (Registry): The registry that holds the AI tool adapters.
        logger (Logger): The logger of the step.

    Notes:
        - The tools listed are the adapters the registry holds, first-party and third-party alike.
    """

    NUMBER: ClassVar[int] = 4
    TITLE: ClassVar[str] = "AI coding tools"
    KEY: ClassVar[str] = "ai-tools"
    STAYS_IN_PROJECT: ClassVar[str] = "Specifications, the rule index, hooks and CI always stay in the project."

    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            registry (Registry): The registry that holds the AI tool adapters.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.registry = registry
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _scope_names(self, adapter: AiToolAdapter) -> List[AiToolScope]:
        """List the scopes of an adapter.

        Args:
            adapter (AiToolAdapter): The adapter.

        Returns:
            List[AiToolScope]: Its scopes, in its order.
        """
        return [AiToolScope(spec.name) for spec in adapter.scopes()]

    def _describe(self, adapter: AiToolAdapter) -> str:
        """Build the line that lists one adapter.

        Args:
            adapter (AiToolAdapter): The adapter.

        Returns:
            str: Its name, its scopes and whether it is found.
        """
        scopes = self._scope_names(adapter)
        both = AiToolScope.PROJECT in scopes and AiToolScope.GLOBAL in scopes
        availability = adapter.check_available()
        found = "not found"
        if availability.installed:
            found = f"found: {availability.version}" if availability.version else "found"
        scope_text = "project or global" if both else "project"
        self.logger.debug("Described %s.", adapter.ID)
        return f"{adapter.DISPLAY_NAME}: {scope_text}, {found}"

    def _scope_of(self, adapter: AiToolAdapter) -> AiToolScope:
        """Give the scope of a chosen adapter, asking when it has both.

        Args:
            adapter (AiToolAdapter): The chosen adapter.

        Returns:
            AiToolScope: The scope chosen, or the project for a project-only adapter.
        """
        scopes = self._scope_names(adapter)
        if AiToolScope.PROJECT not in scopes or AiToolScope.GLOBAL not in scopes:
            self.logger.debug("%s has the project scope only.", adapter.ID)
            return AiToolScope.PROJECT
        answer = ChoicePrompt(
            self.console,
            f"{adapter.DISPLAY_NAME} scope",
            "ai-tools[].scope",
            choices=[AiToolScope.PROJECT.value, AiToolScope.GLOBAL.value],
            default=AiToolScope.PROJECT.value,
        ).ask()
        scope = AiToolScope(answer)
        match scope:
            case AiToolScope.GLOBAL:
                root = next(spec.root for spec in adapter.scopes() if AiToolScope(spec.name) == AiToolScope.GLOBAL)
                self.console.line(LineKind.INFORMATION, f"{adapter.DISPLAY_NAME} files go to {root}.")
                self.console.line(LineKind.INFORMATION, self.STAYS_IN_PROJECT)
            case AiToolScope.PROJECT:
                self.logger.debug("%s keeps its files in the project.", adapter.ID)
        return scope

    def _choose(self, adapters: List[AiToolAdapter]) -> List[AiToolAdapter]:
        """Ask which adapters to use, until the answer is accepted.

        Args:
            adapters (List[AiToolAdapter]): The adapters listed.

        Returns:
            List[AiToolAdapter]: The adapters chosen, in the order listed.
        """
        by_name: Dict[str, AiToolAdapter] = {adapter.DISPLAY_NAME: adapter for adapter in adapters}
        defaults = [adapter.DISPLAY_NAME for adapter in adapters if adapter.check_available().installed]
        while True:
            picked = MultipleChoicePrompt(
                self.console, "AI coding tools to use", "ai-tools", choices=list(by_name), defaults=defaults
            ).ask()
            if picked:
                return [by_name[name] for name in picked]
            confirmed = ConfirmPrompt(
                self.console, "No AI coding tool chosen. Continue without one?", "ai-tools", default=False
            ).ask()
            if confirmed != ConfirmAnswer.NO:
                self.logger.info("No AI coding tool was chosen.")
                return []
            self.logger.debug("The empty choice was refused.")

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the AI coding tools and their scopes.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with ``ai_tools`` set.

        Raises:
            SESetupNoAiToolError: When the registry holds no adapter.
        """
        adapters = self.adapters()
        if not adapters:
            self.logger.error("The registry holds no AI tool adapter.")
            raise SESetupNoAiToolError(
                "No AI coding tool adapter is installed.",
                "Install a package that provides one, then run `hscaffold init` again.",
            )
        for adapter in adapters:
            self.console.write(self._describe(adapter))
        configs: List[AiToolConfig] = []
        for adapter in self._choose(adapters):
            scope = self._scope_of(adapter)
            for lack in adapter.lacks():
                self.console.line(LineKind.WARNING, lack.message)
            configs.append(AiToolConfig(id=AiToolId(adapter.ID), scope=scope))
        self.logger.info("Chose %d AI coding tools.", len(configs))
        return answers.model_copy(update={"ai_tools": configs})

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the tools chosen with their scopes.

        Args:
            answers (WizardAnswers): The answers, with ``ai_tools`` set.

        Returns:
            str: The tools with their scopes, or ``none``.
        """
        shown = ", ".join(f"{config.id.value} ({config.scope.value})" for config in answers.ai_tools)
        self.logger.debug("Showed %d AI coding tools.", len(answers.ai_tools))
        return shown if shown else "none"

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapters(self) -> List[AiToolAdapter]:
        """Build one adapter per AI tool name the registry holds.

        Returns:
            List[AiToolAdapter]: The adapters, in the registry's order, without those that failed to load.

        Notes:
            - A name whose load fails with a registry error is named in a warning and left out.
        """
        adapters: List[AiToolAdapter] = []
        for name in self.registry.names(RegistryKind.AI_TOOL):
            try:
                implementation = self.registry.get(RegistryKind.AI_TOOL, name)
            except SERegistryError as error:
                self.logger.warning("The AI tool %s was left out: %s.", name, type(error).__name__)
                self.console.line(LineKind.WARNING, f"The AI tool {name} cannot be loaded and is left out.")
                continue
            if not issubclass(implementation, AiToolAdapter):
                self.logger.warning("The class of the AI tool %s is no adapter, so it was left out.", name)
                continue
            adapters.append(implementation())
        self.logger.debug("Built %d adapters.", len(adapters))
        return adapters
