from __future__ import annotations

# Standard library imports
import os
import shutil
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.multiple import MultipleChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.exception import SERegistryError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.exception import SESetupInterviewAnswerInvalidError, SESetupNoPackError
from hscaffold.module.setup.wizard.step.language.question import ToolchainQuestion
from hscaffold.module.setup.wizard.step.step import WizardStep


class LanguageStep(WizardStep):
    """Step 2 of the wizard: the languages of the project, each with its toolchain.

    Attributes:
        NUMBER (ClassVar[int]): The number of the step, 2.
        TITLE (ClassVar[str]): The title of the step.
        KEY (ClassVar[str]): The answer the step gives.
        LOADING_LINE (ClassVar[str]): The line written while the registry is read.
        registry (Registry): The registry the packs are found through.
        toolchains (ToolchainQuestion): The question about the toolchain of a pack.
        environment (Mapping[str, str]): The environment whose ``PATH`` is searched for tools.
        installed (Optional[List[LanguagePack]]): The packs loaded, ``None`` until they are read.
        logger (Logger): The logger of the step.

    Notes:
        - **The engine holds no pack name**: every pack listed comes from the registry and ``describe()``.
    """

    NUMBER: ClassVar[int] = 2
    TITLE: ClassVar[str] = "Languages"
    KEY: ClassVar[str] = "languages"
    LOADING_LINE: ClassVar[str] = "Reading the installed packs and adapters..."

    def __init__(
        self,
        console: TerminalConsole,
        registry: Registry,
        toolchains: Optional[ToolchainQuestion] = None,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            registry (Registry): The registry the packs are found through.
            toolchains (Optional[ToolchainQuestion]): The toolchain question, a new one by default.
            environment (Optional[Mapping[str, str]]): The environment, ``os.environ`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)
        self.registry = registry
        self.toolchains = toolchains if toolchains else ToolchainQuestion(console)
        self.environment: Mapping[str, str] = environment if environment is not None else os.environ
        self.installed: Optional[List[LanguagePack]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _first_tools(self, pack: LanguagePack) -> List[str]:
        """List the tools of the first toolchain of a pack.

        Args:
            pack (LanguagePack): The pack.

        Returns:
            List[str]: The programs of its first toolchain.
        """
        return self.toolchains.tools(pack, pack.describe().toolchains[0])

    def _toolchain_of(self, pack: LanguagePack, choice: LanguageChoice) -> str:
        """Give the toolchain a choice runs.

        Args:
            pack (LanguagePack): The pack chosen.
            choice (LanguageChoice): The choice.

        Returns:
            str: The toolchain named, or the first one the pack declares.
        """
        return choice.toolchain if choice.toolchain else pack.describe().toolchains[0]

    def _warn_missing(self, pack: LanguagePack, choice: LanguageChoice) -> None:
        """Warn about each tool of a chosen toolchain that is not on the path.

        Args:
            pack (LanguagePack): The pack chosen.
            choice (LanguageChoice): The choice.
        """
        path = self.environment.get("PATH", "")
        name = pack.describe().name
        for tool in self.toolchains.tools(pack, self._toolchain_of(pack, choice)):
            if shutil.which(tool, path=path) is None:
                self.logger.warning("%s was not found, needed by the %s pack.", tool, name)
                self.console.line(LineKind.WARNING, f"{tool} was not found, needed by the {name} pack.")

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the languages, then the toolchain of each.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with ``languages`` set.

        Raises:
            SESetupNoPackError: If no language pack is installed.
        """
        self.console.write(self.LOADING_LINE)
        packs = self.packs()
        if not packs:
            self.logger.error("No language pack is installed.")
            raise SESetupNoPackError(
                "No language pack is installed.",
                "Install a language pack, then run the setup again.",
            )
        by_name: Dict[str, LanguagePack] = {}
        for pack in packs:
            description = pack.describe()
            by_name[description.name] = pack
            self.console.text(f"{description.name}   {', '.join(self._first_tools(pack))}")
        names = list(by_name)
        picked: List[str] = []
        while not picked:
            picked = MultipleChoicePrompt(
                self.console,
                "Which languages does the project use?",
                self.KEY,
                choices=names,
                defaults=[names[0]],
            ).ask()
            if not picked:
                confirm = ConfirmPrompt(
                    self.console, "Set up the harness without a skeleton?", "no-skeleton", default=False
                ).ask()
                if confirm != ConfirmAnswer.NO:
                    break
        chosen: List[LanguageChoice] = []
        for name in picked:
            choice = self.toolchains.choose(by_name[name])
            self._warn_missing(by_name[name], choice)
            chosen.append(choice)
        self.logger.info("Chose %d languages.", len(chosen))
        return answers.model_copy(update={"languages": chosen})

    def _check(self, answers: WizardAnswers) -> WizardAnswers:
        """Check the languages of the interview against the installed packs.

        Args:
            answers (WizardAnswers): The answers, with ``languages`` set by the interview.

        Returns:
            WizardAnswers: The answers, unchanged.

        Raises:
            SESetupInterviewAnswerInvalidError: If a language names a pack that is not installed.
        """
        by_id = {pack.describe().id: pack for pack in self.packs()}
        for choice in answers.languages:
            if choice.id not in by_id:
                self.logger.error("The interview names the pack %s, which is not installed.", choice.id)
                raise SESetupInterviewAnswerInvalidError(
                    f"The interview names the language {choice.id!r}, which is not installed.",
                    "Install its pack, or answer the languages again.",
                )
            if choice.toolchain is not None:
                self.toolchains.validate(by_id[choice.id], choice.toolchain)
        self.logger.debug("The %d languages of the interview are installed.", len(answers.languages))
        return answers

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the languages in words.

        Args:
            answers (WizardAnswers): The answers, with ``languages`` set.

        Returns:
            str: The pack names, a non-default toolchain in brackets, or ``none``.
        """
        if not answers.languages:
            self.logger.debug("No language was chosen.")
            return "none"
        names = {pack.describe().id: pack.describe().name for pack in self.packs()}
        parts = [
            names.get(choice.id, choice.id) + (f" ({choice.toolchain})" if choice.toolchain else "")
            for choice in answers.languages
        ]
        return ", ".join(parts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def packs(self) -> List[LanguagePack]:
        """Load the installed language packs, once.

        Returns:
            List[LanguagePack]: One instance per registered name, leaving out a name that cannot be loaded.
        """
        if self.installed is not None:
            return self.installed
        loaded: List[LanguagePack] = []
        for name in self.registry.names(RegistryKind.LANGUAGE_PACK):
            try:
                pack_class = self.registry.get(RegistryKind.LANGUAGE_PACK, name)
            except SERegistryError as error:
                self.logger.warning("The pack %s was left out: %s", name, error)
                self.console.line(LineKind.WARNING, f"The pack {name} was left out: {error}")
                continue
            pack = pack_class()
            if isinstance(pack, LanguagePack):
                loaded.append(pack)
        self.installed = loaded
        self.logger.info("Loaded %d language packs.", len(loaded))
        return loaded
