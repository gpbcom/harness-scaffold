from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence, Type

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan


class CaptureFactory(RunnableFactory[Capture]):
    """Factory that builds the capture of any driver, screened for real-looking personal data.

    Attributes:
        driver (Type[Capture]): The class of the driver.
        requests (List[CaptureRequest]): The screenshots to take, in order.
        settings (Optional[CaptureSettings]): The settings of the capture, the defaults of the driver when ``None``.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        driver: Type[Capture],
        requests: Sequence[CaptureRequest],
        settings: Optional[CaptureSettings] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            driver (Type[Capture]): The class of the driver.
            requests (Sequence[CaptureRequest]): The screenshots to take, in order.
            settings (Optional[CaptureSettings]): The settings of the capture.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.driver = driver
        self.requests: List[CaptureRequest] = list(requests)
        self.settings = settings
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> Capture:
        """Build a new capture of the driver.

        Returns:
            Capture: A new capture, not yet initialised.
        """
        self.logger.debug("Creating a %s for %d requests.", self.driver.__name__, len(self.requests))
        return self.driver(self.requests, self.settings, PrivacyScan())
