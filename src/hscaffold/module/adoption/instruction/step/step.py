from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.instruction.extraction.extraction import InstructionExtractor
from hscaffold.module.adoption.instruction.view.view import InstructionView
from hscaffold.module.adoption.step.step import AdoptStep


class InstructionStep(AdoptStep):
    """Second step of ``adopt``: extract the rules of the AI coding tool instructions.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.INSTRUCTION``.
        extraction (Optional[InstructionExtraction]): What the step extracted, ``None`` before it runs.
        logger (Logger): Logger instance.

    Notes:
        - ``AdoptStepRegistry`` finds this class in its module.
        - An unreadable file raises nothing: it is a gap in the extraction.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION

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
        self.extraction: Optional[InstructionExtraction] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Extract the rules, add them to the state and display the result."""
        extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)
        self.state.rules = [*self.state.rules, *extraction.rules]
        self.extraction = extraction
        InstructionView(self.console).display(extraction)
        self.logger.info("Extracted %d rules.", len(extraction.rules))
