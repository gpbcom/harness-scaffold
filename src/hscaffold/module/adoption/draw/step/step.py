from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.screen.draft.result.result import DraftResult
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.screen.spec.drawing.drawing import ScreenDrawing
from hscaffold.module.adoption.step.step import AdoptStep


class AdoptDrawStep(AdoptStep):
    """Step of ``adopt`` that draws the screen specifications of an existing application (UC-F10-08, FL-F10-02).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.DRAW``.
        results (List[DraftResult]): One result per screen, empty until ``perform`` ends.
        logger (Logger): Logger instance.

    Notes:
        - ``ScreenDrawing`` does the work: it leaves a project without a graphical interface alone (BR-F10-01) and
          names the step to run first when the screen inventory or the screenshots are missing.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW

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
        self.results: List[DraftResult] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Draw the screens of the project and keep the exit code and the results.

        Raises:
            SESpecOwnerFolderMissing: When an owner has no screens folder.
            SEDrawingRecordUnreadableError: When the record of the drawing cannot be read or written.
        """
        drawing = ScreenDrawing(self.state.root, self.console)
        self.exit_code = await drawing.draw_screens()
        self.results = list(drawing.results)
        self.logger.info("Ran the draw step with the exit code %d.", self.exit_code)
