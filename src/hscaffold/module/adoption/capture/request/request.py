from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureSourceError
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile


class ApplicationRequestBuilder:
    """Turns a shot of a running application into a capture request.

    Attributes:
        root (Path): The project root, which the path of a shot is relative to.
        base_url (str): The address the application is served at.
        logger (Logger): The logger of the class.
    """

    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            root (Path): The project root.
            base_url (str): The address the application is served at.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.base_url = base_url

    ############################
    # Publicly Exposed Methods #
    ############################

    def target(self, route: str) -> str:
        """Give the address of a route.

        Args:
            route (str): The route, which starts with a slash.

        Returns:
            str: The base address followed by the route.
        """
        return self.base_url.rstrip("/") + route

    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest:
        """Build the capture request of one shot.

        Args:
            shot (ApplicationShot): The shot.
            interface (InterfaceConfig): Its interface.
            capture (CaptureConfig): The capture settings.

        Returns:
            CaptureRequest: The request, writing to the staging file beside the PNG.

        Raises:
            SEAdoptionCaptureSourceError: When the interface has no device of the name the shot gives.
        """
        device = next((item for item in interface.devices if item.name == shot.device), None)
        if device is None:
            self.logger.error("The interface %s has no device %s.", interface.name, shot.device)
            raise SEAdoptionCaptureSourceError(
                f"The interface {interface.name} has no device {shot.device}.",
                "Declare the device under gui.interfaces.devices in harness.yaml.",
            )
        self.logger.debug("Built the capture request of %s.", shot.path)
        return CaptureRequest(
            interface=interface.name,
            kind=interface.kind,
            engine=interface.engine or InterfaceEngine.BROWSER,
            origin=CaptureOrigin.APPLICATION,
            target=self.target(shot.route),
            screen=shot.screen,
            state=shot.state,
            device=device,
            theme=shot.theme,
            locale=capture.locale,
            timezone=capture.timezone,
            clock=capture.clock,
            output=str(ScreenshotFile().staging(self.root / shot.path)),
            timeout_s=capture.timeout_s,
        )
