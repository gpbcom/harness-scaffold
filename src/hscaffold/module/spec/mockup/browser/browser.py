from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.model.module.spec.mockup.render.render import MockupRender
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing


class MockupBrowser(AsyncRunnable):
    """Open mock-up files through a capture driver and collect what the pages report.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time allowed to load one file, in seconds.
        MISSING_CAUSE (ClassVar[str]): The cause of a missing browser.
        MISSING_ACTION (ClassVar[str]): The action a missing browser suggests.
        paths (List[Path]): The mock-up files to open, in order.
        capture (Capture): The capture that opens them.
        renders (List[MockupRender]): One render per path, empty until ``run`` ends.
        logger (Logger): Logger instance.

    Notes:
        - The capture driver decides what a page may request and what it reports.
        - Built only by ``MockupBrowserFactory``.
    """

    TIMEOUT_S: ClassVar[int] = 30
    MISSING_CAUSE: ClassVar[str] = "No browser found for the capture."
    MISSING_ACTION: ClassVar[str] = "Run `hscaffold doctor` to see how to install it."

    def __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None:
        """Create the browser runnable.

        Args:
            paths (Sequence[Path]): The mock-up files to open, in order.
            capture (Capture): The capture that opens them.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.paths: List[Path] = list(paths)
        self.capture = capture
        self.renders: List[MockupRender] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Initialise the capture.

        Raises:
            SESpecMockupBrowserMissing: If the capture has no tool to open the files with.
        """
        try:
            await self.capture.initialize()
        except SECaptureUnavailableError as error:
            self.logger.error("The capture is unavailable (%s).", type(error).__name__)
            raise SESpecMockupBrowserMissing(self.MISSING_CAUSE, self.MISSING_ACTION) from error
        self.logger.debug("Initialised the capture.")

    async def run(self) -> None:
        """Open every file in order and append one render each to ``renders``."""
        self.logger.debug("Opening %d files.", len(self.paths))
        for path in self.paths:
            render = await self.capture.inspect(path, self.TIMEOUT_S)
            self.renders.append(render)
            self.logger.info("Rendered %s, clean: %s.", path, render.is_clean)

    async def close(self) -> None:
        """Close the capture, safely after a partial ``initialize`` and when called twice."""
        await self.capture.close()
        self.logger.debug("Closed the capture.")
