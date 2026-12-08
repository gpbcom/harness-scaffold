from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project_management.enums import ProjectManagementTool
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.steps.step import WizardStep
from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.prompts.choices.prompt_multiple_choice import MultipleChoicePrompt
from hscaffold.terminal.themes.enums import LineKind


class ModuleStep(WizardStep):
    """The fifth step of the setup wizard: the modules of the engine to switch on.

    Attributes:
        NUMBER (ClassVar[int]): The number of the step, 5.
        TITLE (ClassVar[str]): The title of the step.
        KEY (ClassVar[str]): The ``harness.yaml`` key the step answers, ``modules``.
        BUILT_MODULES (ClassVar[Tuple[str, ...]]): The modules the engine has built, none in P2.
        NOT_BUILT (ClassVar[str]): The mark of a module not built.
        MODULE_HELP (ClassVar[Dict[str, str]]): One line of help per module.
        REQUIRES (ClassVar[Tuple[Tuple[str, str], ...]]): Pairs of a module and the module it needs.
        built_modules (List[str]): The modules built, which the step offers.
        logger (Logger): The logger of the step.

    Notes:
        - A module not built stays false, whatever is asked.
    """

    NUMBER: ClassVar[int] = 5
    TITLE: ClassVar[str] = "Modules"
    KEY: ClassVar[str] = "modules"
    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()
    NOT_BUILT: ClassVar[str] = "(not available yet)"
    MODULE_HELP: ClassVar[Dict[str, str]] = {
        "tickets": "Tickets, plan and run.",
        "specs": "Specifications and retro-specs.",
        "board": "Board, GitFlow and release.",
        "rules": "Rules and enforcement.",
        "qa": "QA persona fleet.",
    }
    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = (("board", "tickets"), ("tickets", "rules"))

    def __init__(
        self,
        console: TerminalConsole,
        built_modules: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            console (TerminalConsole): The console to write and read through.
            built_modules (Optional[Sequence[str]]): The modules built, ``BUILT_MODULES`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)
        self.built_modules: List[str] = list(self.BUILT_MODULES if built_modules is None else built_modules)

    ############################
    # Internal Helpers Methods #
    ############################

    def _apply_requirements(self, flags: Dict[str, bool]) -> Dict[str, bool]:
        """Switch on what a chosen module needs, or switch it off when that is not built.

        Args:
            flags (Dict[str, bool]): The flag of each module.

        Returns:
            Dict[str, bool]: The flags once every requirement holds.
        """
        changed = True
        while changed:
            changed = False
            for module, needed in self.REQUIRES:
                if not flags[module] or flags[needed]:
                    continue
                changed = True
                if needed in self.built_modules:
                    flags[needed] = True
                    self.console.line(LineKind.INFORMATION, f"{needed} is switched on, because {module} needs it.")
                else:
                    flags[module] = False
                    self.console.line(
                        LineKind.INFORMATION,
                        f"{module} is switched off, because it needs {needed}, which is not built.",
                    )
        self.logger.debug("Applied the requirements.")
        return flags

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        """Ask the modules to switch on.

        Args:
            answers (WizardAnswers): The answers so far.

        Returns:
            WizardAnswers: The answers with ``modules`` set.
        """
        names = list(ModulesConfig.model_fields)
        defaults = ModulesConfig()
        for name in names:
            mark = "" if name in self.built_modules else f" {self.NOT_BUILT}"
            self.console.write(f"{name}: {self.MODULE_HELP.get(name, '')}{mark}")
        offered = [name for name in names if name in self.built_modules]
        picked: List[str] = []
        if offered:
            picked = MultipleChoicePrompt(
                self.console,
                "Modules to switch on",
                "modules",
                choices=offered,
                defaults=[name for name in offered if getattr(defaults, name)],
            ).ask()
        else:
            self.logger.warning("No module is built, so none is offered.")
        flags = self._apply_requirements({name: name in picked for name in names})
        project_management = answers.project_management
        if project_management and project_management.tool == ProjectManagementTool.NONE and flags.get("board"):
            self.console.line(LineKind.INFORMATION, "The board keeps its state in the repository only.")
        self.logger.info("Switched on %d modules.", sum(flags.values()))
        return answers.model_copy(update={"modules": ModulesConfig(**flags)})

    def _shown(self, answers: WizardAnswers) -> str:
        """Give the modules switched on.

        Args:
            answers (WizardAnswers): The answers, with ``modules`` set.

        Returns:
            str: The modules switched on, or ``none``.
        """
        modules = answers.modules
        on = [name for name in ModulesConfig.model_fields if modules and getattr(modules, name)]
        self.logger.debug("Showed %d modules switched on.", len(on))
        return ", ".join(on) if on else "none"
