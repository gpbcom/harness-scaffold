from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.spec.mockup.browser.browser import MockupBrowser


class MockupBrowserFactory(RunnableFactory[MockupBrowser]):
    """Factory that builds the headless browser of the mock-ups.

    Attributes:
        paths (List[Path]): The mock-up files to open.
        executable (Optional[str]): The Chromium executable to launch, or ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the factory.

        Args:
            paths (Sequence[Path]): The mock-up files to open.
            executable (Optional[str]): The Chromium executable to launch, or ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.paths: List[Path] = list(paths)
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> MockupBrowser:
        """Build a new browser over the paths.

        Returns:
            MockupBrowser: A new browser, not yet initialised.
        """
        self.logger.debug("Creating a browser over %d files.", len(self.paths))
        return MockupBrowser(self.paths, self.executable)
