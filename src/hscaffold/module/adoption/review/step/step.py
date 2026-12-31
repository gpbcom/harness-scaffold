from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.review.review import RuleReview
from hscaffold.module.adoption.step.step import AdoptStep
from hscaffold.module.lifecycle.company.choice.choice import CompanyChoice


class ReviewStep(AdoptStep):
    """Step of ``adopt`` that reviews the proposed rules and confirms them (UC-F2-06).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.REVIEW``.
        logger (Logger): Logger instance.

    Notes:
        - The step knows nothing of the registry of steps: it finds this class in its module.
        - A review file that cannot be read raises ``SEReviewFileError``, which passes out of ``execute``.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.REVIEW

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(state, console, registry)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Review the rules of the state, keep the accepted ones, ask for the company and set the exit code.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer about the company.

        Notes:
            - A cancelled review asks nothing about the company.
        """
        outcome = RuleReview(self.state.root, self.console).review(self.state.rules)
        self.state.rules = outcome.accepted
        if outcome.cancelled:
            self.logger.info("The review was cancelled.")
            self.exit_code = ExitCode.CANCELLED
        else:
            self.logger.info("Kept %d accepted rules.", len(self.state.rules))
            self.exit_code = ExitCode.SUCCESS
            choice = CompanyChoice(self.state.root, self.console)
            pin = await choice.choose()
            if pin is not None:
                self.state.extends = choice.extends(pin)
                self.logger.info("Kept the company configuration in the state.")
