from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.review.merge.merge import RuleMerge
from hscaffold.module.adoption.step.step import AdoptStep


class MergeStep(AdoptStep):
    """Step of ``adopt`` that merges the rules of every source into one rule each.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.MERGE``.
        logger (Logger): Logger instance.

    Notes:
        - The step knows nothing of the registry of steps: it finds this class in its module.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.MERGE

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
        """Merge the rules of the state, keeping the exit code at success."""
        before = len(self.state.rules)
        self.state.rules = RuleMerge().merge(self.state.rules)
        self.logger.info("Merged %d rules into %d.", before, len(self.state.rules))
