from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Type

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.module.spec.capture.factory.factory import CaptureFactory
from hscaffold.module.spec.mockup.browser.browser import MockupBrowser


class MockupBrowserFactory(RunnableFactory[MockupBrowser]):
    """Factory that builds the browser of the mock-ups over a capture driver.

    Attributes:
        paths (List[Path]): The mock-up files to open.
        driver (Type[Capture]): The class of the capture driver.
        executable (Optional[str]): The executable the driver launches, its own when ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        paths: Sequence[Path],
        driver: Type[Capture],
        executable: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            paths (Sequence[Path]): The mock-up files to open.
            driver (Type[Capture]): The class of the capture driver.
            executable (Optional[str]): The executable the driver launches, its own when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.paths: List[Path] = list(paths)
        self.driver = driver
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> MockupBrowser:
        """Build a new browser over the paths, with a capture of its own.

        Returns:
            MockupBrowser: A new browser, not yet initialised.
        """
        self.logger.debug("Creating a browser over %d files.", len(self.paths))
        settings = CaptureSettings(executable=self.executable)
        return MockupBrowser(self.paths, CaptureFactory(self.driver, [], settings).create())
