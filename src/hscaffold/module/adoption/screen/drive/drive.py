from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.adapter.capture.exception import SECaptureError, SECaptureUnsupportedInterfaceError
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from hscaffold.module.spec.capture.factory.factory import CaptureFactory


class ScreenDrive:
    """Drive the running application to each screen and state through the capture interface (I-T12-01).

    Attributes:
        gui (GuiConfig): The ``gui`` section, whose states and capture settings are used.
        interface (InterfaceConfig): The interface the screens belong to.
        base_url (str): The address of the application, without a final ``/``.
        output (Path): The folder of the images, which the caller owns.
        capture (Optional[Callable[[Sequence[CaptureRequest]], Capture]]): Builds the capture of a list of requests,
            that of the driver ``gui.capture.driver`` names when ``None``.
        registry (Registry): The registry that finds the capture drivers.
        logger (Logger): Logger of the drive.

    Notes:
        - **A state that is not reached is a miss with its cause**, and the others are still driven.
    """

    def __init__(
        self,
        gui: GuiConfig,
        interface: InterfaceConfig,
        base_url: str,
        output: Path,
        capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None,
        registry: Optional[Registry] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the drive.

        Args:
            gui (GuiConfig): The ``gui`` section.
            interface (InterfaceConfig): The interface the screens belong to.
            base_url (str): The address of the application.
            output (Path): The folder of the images, never the application's folder.
            capture (Optional[Callable[[Sequence[CaptureRequest]], Capture]]): Builds the capture of a list of
                requests, that of the driver ``gui.capture.driver`` names when ``None``.
            registry (Optional[Registry]): The registry that finds the capture drivers, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.gui = gui
        self.interface = interface
        self.base_url = base_url.rstrip("/")
        self.output = output
        self.capture = capture
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _capture(self, requests: Sequence[CaptureRequest]) -> Capture:
        """Build the capture of the requests.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take.

        Returns:
            Capture: The capture, not yet initialised.

        Raises:
            SECaptureDriverUnknownError: When no installed package registers ``gui.capture.driver``.
            SECaptureDriverUnloadableError: When the capture driver cannot be loaded.
        """
        self.logger.debug("Building the capture of %d requests.", len(requests))
        if self.capture is not None:
            return self.capture(requests)
        lookup = CaptureDriver(self.registry)
        driver = lookup.resolve(lookup.chosen(self.gui))
        return CaptureFactory(driver, requests, CaptureSettings(base_url=self.base_url)).create()

    def _miss(self, request: CaptureRequest, account: Optional[str], error: SECaptureError) -> ScreenMiss:
        """Word the state that a capture did not reach.

        Args:
            request (CaptureRequest): The request that failed.
            account (Optional[str]): The test account used, ``None`` when none was.
            error (SECaptureError): Why it failed.

        Returns:
            ScreenMiss: The miss, saying ``not captured`` when the tool does not support the interface.
        """
        if isinstance(error, SECaptureUnsupportedInterfaceError):
            cause = f"not captured: {error.message}"
        else:
            cause = f"{type(error).__name__}: {error.message}"
        self.logger.debug("Did not reach the state %s of %s.", request.state, request.screen)
        return ScreenMiss(
            interface=request.interface, route=request.screen, state=request.state, account=account, cause=cause
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]:
        """Give one capture request per screen and per state, screens first then states.

        Args:
            screens (Sequence[FoundScreen]): The screens of the interface.

        Returns:
            List[CaptureRequest]: The requests, on the first device and theme of the interface.
        """
        settings = self.gui.capture if self.gui.capture else CaptureConfig()
        engine = self.interface.engine if self.interface.engine else InterfaceEngine.BROWSER
        pairs: List[Tuple[FoundScreen, str]] = [(screen, state) for screen in screens for state in self.gui.states]
        requests = [
            CaptureRequest(
                interface=self.interface.name,
                kind=self.interface.kind,
                engine=engine,
                origin=CaptureOrigin.APPLICATION,
                target=self.base_url + screen.route,
                screen=screen.route,
                state=state,
                device=self.interface.devices[0],
                theme=self.interface.themes[0],
                locale=settings.locale,
                timezone=settings.timezone,
                clock=settings.clock,
                output=str(self.output / f"{index}.png"),
                timeout_s=settings.timeout_s,
            )
            for index, (screen, state) in enumerate(pairs)
        ]
        self.logger.debug("Built %d requests for %d screens.", len(requests), len(screens))
        return requests

    async def drive(
        self, screens: Sequence[FoundScreen], account: Optional[str]
    ) -> Tuple[List[FoundScreen], List[ScreenMiss]]:
        """Drive the application to each screen and state.

        Args:
            screens (Sequence[FoundScreen]): The screens of the interface.
            account (Optional[str]): The name of the test account, ``None`` when none is used.

        Returns:
            Tuple[List[FoundScreen], List[ScreenMiss]]: The screens in the order given, with the states reached and
                the account, and the misses.

        Notes:
            - An ``SECaptureUnavailableError`` of the capture is raised to the caller, as are the errors of a driver
              that is unknown or cannot be loaded, before any capture.
        """
        requests = self.requests(screens)
        capture = self._capture(requests)
        await capture.execute()
        outcomes: List[Union[CaptureResult, SECaptureError]] = capture.outcomes
        reached = {screen.route: screen for screen in screens}
        misses: List[ScreenMiss] = []
        for request, outcome in zip(requests, outcomes, strict=True):
            if isinstance(outcome, SECaptureError):
                misses.append(self._miss(request, account, outcome))
            else:
                reached[request.screen] = reached[request.screen].with_state(request.state, account)
        self.logger.info("Drove %d screens, %d states not reached.", len(screens), len(misses))
        return [reached[screen.route] for screen in screens], misses
