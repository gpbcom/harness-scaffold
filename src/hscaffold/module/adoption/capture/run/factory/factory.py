from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Type

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.capture.run.run import ApplicationCaptureRun


class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]):
    """Factory that builds the run capturing the screenshots of a running application.

    Attributes:
        root (Path): The project folder.
        folder (str): The screenshots folder, relative to the project folder.
        shots (List[ApplicationShot]): The shots to take.
        requests (List[CaptureRequest]): One capture request per shot, in the same order.
        base_url (str): The address of the application.
        executable (Optional[str]): The Chromium executable to launch, or ``None``.
        factory (Optional[RunnableFactory[Capture]]): The factory of the capture, or ``None``.
        driver (Optional[Type[Capture]]): The capture driver's class, the default one when ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        folder: str,
        shots: Sequence[ApplicationShot],
        requests: Sequence[CaptureRequest],
        base_url: str,
        executable: Optional[str] = None,
        factory: Optional[RunnableFactory[Capture]] = None,
        driver: Optional[Type[Capture]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The project folder.
            folder (str): The screenshots folder, relative to the project folder.
            shots (Sequence[ApplicationShot]): The shots to take.
            requests (Sequence[CaptureRequest]): One capture request per shot, in the same order.
            base_url (str): The address of the application.
            executable (Optional[str]): The Chromium executable to launch, or ``None``.
            factory (Optional[RunnableFactory[Capture]]): The factory of the capture, or ``None``.
            driver (Optional[Type[Capture]]): The capture driver's class, the default one when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.root = root
        self.folder = folder
        self.shots: List[ApplicationShot] = list(shots)
        self.requests: List[CaptureRequest] = list(requests)
        self.base_url = base_url
        self.executable = executable
        self.factory = factory
        self.driver = driver
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ApplicationCaptureRun:
        """Build a new run over the values of the factory.

        Returns:
            ApplicationCaptureRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating a capture run over %d shots.", len(self.shots))
        return ApplicationCaptureRun(
            self.root, self.folder, self.shots, self.requests, self.base_url, self.executable, self.factory, self.driver
        )
