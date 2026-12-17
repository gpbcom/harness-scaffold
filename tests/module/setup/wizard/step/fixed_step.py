from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.step import WizardStep


class FixedStep(WizardStep):
    """A stand-in step that answers fixed languages and counts its asks."""

    NUMBER: ClassVar[int] = 2
    TITLE: ClassVar[str] = "Languages"
    KEY: ClassVar[str] = "languages"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        super().__init__(console, logger)
        self.asked = 0

    ############################
    # Internal Helpers Methods #
    ############################

    def _ask(self, answers: WizardAnswers) -> WizardAnswers:
        self.asked += 1
        return answers.model_copy(update={"languages": [LanguageChoice(id="python")]})

    def _shown(self, answers: WizardAnswers) -> str:
        return ", ".join(choice.id.capitalize() for choice in answers.languages)
