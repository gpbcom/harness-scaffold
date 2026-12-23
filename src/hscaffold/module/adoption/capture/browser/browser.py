from __future__ import annotations

# Standard library imports
import platform
import time
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Sequence, Tuple
from urllib.parse import urljoin, urlsplit

# Third-party imports
from playwright.async_api import (
    APIResponse,
    BrowserContext,
    Error,
    Page,
    Route,
    WebSocketRoute,
)
from playwright.async_api import (
    TimeoutError as PlaywrightTimeoutError,
)

# First-party imports
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.module.spec.capture.browser.browser import BrowserCapture
from hscaffold.module.spec.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
)
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan


class ApplicationBrowserCapture(BrowserCapture):
    """Photograph the screens of a running application in a headless Chromium.

    Attributes:
        REFUSED_ACTION (ClassVar[str]): The action a page with personal data suggests.
        DEFAULT_PORTS (ClassVar[Dict[str, int]]): The port of a URL that names none, by scheme.
        REDIRECT_STATUSES (ClassVar[FrozenSet[int]]): The statuses that send the browser to another address.
        REDIRECTS_MAX (ClassVar[int]): The most redirects one request follows.
        base_url (str): The address of the application.
        refusals (Dict[str, List[PrivacyFinding]]): The findings of each refused page, by output of its request.
        logger (Logger): Logger instance.

    Notes:
        - **Only the application's scheme, host and port are reached**, redirects included.
        - **The browser follows a redirect without asking the route**, so the route walks the chain before it lets
          the browser follow it, and each later hop is asked twice.
        - **Service workers are blocked and WebSockets closed**, since neither goes through the route.
        - The content security policy of a page is bypassed, so that the animation-free style always applies.
        - **A page that shows real-looking personal data is refused and no file is written** (BR-F10-06).
        - Built only by ``ApplicationBrowserCaptureFactory``.
    """

    REFUSED_ACTION: ClassVar[str] = (
        "Load test data only in the application's test environment, then run the capture again."
    )
    DEFAULT_PORTS: ClassVar[Dict[str, int]] = {"http": 80, "https": 443, "ws": 80, "wss": 443}
    REDIRECT_STATUSES: ClassVar[FrozenSet[int]] = frozenset({301, 302, 303, 307, 308})
    REDIRECTS_MAX: ClassVar[int] = 20

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        base_url: str,
        executable: Optional[str] = None,
        limit: int = 1,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the capture of a running application.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take, in order.
            base_url (str): The address of the application.
            executable (Optional[str]): The Chromium executable to launch, or ``None`` for Playwright's own.
            limit (int): The most captures that run at once.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(requests, executable, limit)
        self.base_url = base_url
        self.refusals: Dict[str, List[PrivacyFinding]] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _origin(self, url: str) -> Tuple[str, Optional[str], Optional[int]]:
        """Give the scheme, host and port of a URL.

        Args:
            url (str): The URL.

        Returns:
            Tuple[str, Optional[str], Optional[int]]: The three, the port of the scheme when the URL names none.
        """
        parts = urlsplit(url)
        port = parts.port if parts.port is not None else self.DEFAULT_PORTS.get(parts.scheme)
        self.logger.debug("Read the origin of a %s URL.", parts.scheme)
        return parts.scheme, parts.hostname, port

    def _is_local(self, url: str) -> bool:
        """Tell whether a request may go through.

        Args:
            url (str): The URL of a request.

        Returns:
            bool: ``True`` for a scheme of ``LOCAL_SCHEMES`` and for the origin of the application.
        """
        allowed = urlsplit(url).scheme in self.LOCAL_SCHEMES or self._origin(url) == self._origin(self.base_url)
        self.logger.debug("Judged a request: allowed is %s.", allowed)
        return allowed

    def _block(self, blocked: List[str], url: str) -> None:
        """Name a request that does not go through.

        Args:
            blocked (List[str]): The blocked URLs of the capture, which this adds to.
            url (str): The URL of the request.
        """
        blocked.append(url)
        self.logger.warning("Request blocked to the host %s.", urlsplit(url).hostname)

    async def _foreign_redirect(self, route: Route, response: APIResponse) -> Optional[str]:
        """Walk the redirects of a response and give the first address that may not be reached.

        Args:
            route (Route): The intercepted request.
            response (APIResponse): Its response, with no redirect followed.

        Returns:
            Optional[str]: The first address of the chain that does not go through, or ``None``.

        Raises:
            SECaptureTargetUnreachableError: If the chain holds more than ``REDIRECTS_MAX`` redirects.

        Notes:
            - Later hops are asked with ``GET``, so that walking a chain sends nothing twice to the application.
        """
        url = route.request.url
        for _ in range(self.REDIRECTS_MAX):
            location = response.headers.get("location")
            if response.status not in self.REDIRECT_STATUSES or location is None:
                self.logger.debug("The redirects stay in the application.")
                return None
            url = urljoin(url, location)
            if not self._is_local(url):
                self.logger.debug("A redirect leaves the application.")
                return url
            response = await route.fetch(url=url, method="GET", max_redirects=0, timeout=0)
        self.logger.error("A request redirects more than %d times.", self.REDIRECTS_MAX)
        raise SECaptureTargetUnreachableError(
            "A request of the application redirects too many times.", "Fix the redirect loop of the application."
        )

    async def _route(self, blocked: List[str], route: Route) -> None:
        """Let a request of the application through and abort and name any other.

        Args:
            blocked (List[str]): The blocked URLs of the capture, which this adds to.
            route (Route): The intercepted request.
        """
        url = route.request.url
        try:
            if not self._is_local(url):
                self._block(blocked, url)
                await route.abort()
                return
            response = await route.fetch(max_redirects=0, timeout=0)
            foreign = await self._foreign_redirect(route, response)
            if foreign is None:
                await route.fulfill(response=response)
                return
            self._block(blocked, foreign)
            await route.abort()
        except (Error, SECaptureTargetUnreachableError) as error:
            self.logger.warning("A request failed (%s).", type(error).__name__)
            await route.abort()

    async def _route_socket(self, blocked: List[str], socket: WebSocketRoute) -> None:
        """Close a WebSocket, whose scheme is never the application's, and name it.

        Args:
            blocked (List[str]): The blocked URLs of the capture, which this adds to.
            socket (WebSocketRoute): The intercepted WebSocket, not connected to any server.
        """
        self._block(blocked, socket.url)
        await socket.close()
        self.logger.debug("Closed a WebSocket before it reached a server.")

    async def _open(self, context: BrowserContext, request: CaptureRequest) -> Page:
        """Open the address in a page of the context and wait until it is stable.

        Args:
            context (BrowserContext): The context of the request.
            request (CaptureRequest): The request.

        Returns:
            Page: The page, loaded, with its fonts ready.

        Raises:
            SECaptureTimeoutError: If the page does not settle in time.
            SECaptureTargetUnreachableError: If the address does not answer.
            SECaptureStateNotReachedError: If there is no response or its status is 400 or more.
        """
        timeout_ms = request.timeout_s * 1000
        page = await context.new_page()
        page.set_default_timeout(timeout_ms)
        try:
            response = await page.goto(request.target, wait_until="load", timeout=timeout_ms)
            if response is not None and response.status < 400:
                await page.add_style_tag(content=self.STYLE)
                await page.evaluate("document.fonts.ready.then(() => true)")
        except PlaywrightTimeoutError as error:
            self.logger.error("The page did not settle in time (%s).", type(error).__name__)
            raise SECaptureTimeoutError(
                f"The page of {request.screen} did not settle within {request.timeout_s} s.",
                "Raise the capture time limit or simplify the page.",
            ) from error
        except Error as error:
            self.logger.error("Cannot open the address (%s).", type(error).__name__)
            raise SECaptureTargetUnreachableError(
                f"The browser cannot open {request.target} for {request.screen}.",
                "Start the application and check its address.",
            ) from error
        if response is None or response.status >= 400:
            status = "no response" if response is None else f"the status {response.status}"
            self.logger.error("The state of %s is not reached.", request.screen)
            raise SECaptureStateNotReachedError(
                f"The address {request.target} gave {status} for {request.screen}.",
                "Check the address of the screen and the data its state needs.",
            )
        return page

    async def _shoot(self, page: Page, request: CaptureRequest) -> None:
        """Refuse a page with real-looking personal data, then write its screenshot.

        Args:
            page (Page): The loaded page.
            request (CaptureRequest): The request.

        Raises:
            SECaptureRefusedError: If the page shows real-looking personal data.
            SECaptureTimeoutError: If the screenshot is not taken in time.
            SECaptureError: If the browser cannot read the page or take the screenshot.
        """
        try:
            content = await page.content()
        except Error as error:
            self.logger.error("Cannot read the page (%s).", type(error).__name__)
            raise SECaptureError(
                f"The browser cannot read the page of {request.screen}.", "Run the capture again."
            ) from error
        findings = PrivacyScan().scan(content)
        if findings:
            self.refusals[request.output] = findings
            self.logger.error("The page of %s shows %d real-looking personal data.", request.screen, len(findings))
            raise SECaptureRefusedError(
                f"The page at {request.target} shows real-looking personal data of kind {findings[0].kind}: "
                f"{findings[0].text}",
                self.REFUSED_ACTION,
            )
        await super()._shoot(page, request)

    ############################
    # Publicly Exposed Methods #
    ############################

    def capabilities(self) -> CaptureCapabilities:
        """Describe what this tool can photograph.

        Returns:
            CaptureCapabilities: Version 1.0, the three kinds, the browser, Electron and Tauri engines, applications.
        """
        return CaptureCapabilities(
            version_major=self.VERSION_MAJOR,
            version_minor=self.VERSION_MINOR,
            kinds=[InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB],
            engines=[InterfaceEngine.BROWSER, InterfaceEngine.ELECTRON, InterfaceEngine.TAURI],
            origins=[CaptureOrigin.APPLICATION],
            features=[],
        )

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        """Take one screenshot of the application in a new context.

        Args:
            request (CaptureRequest): What to photograph and how.

        Returns:
            CaptureResult: The PNG written, its size and digest, and the requests blocked.

        Raises:
            SECaptureUnsupportedInterfaceError: If the tool cannot photograph this kind, engine and origin.
            SECaptureUnavailableError: If the browser is not launched.
            SECaptureTargetUnreachableError: If the address does not answer.
            SECaptureStateNotReachedError: If there is no response or its status is 400 or more.
            SECaptureTimeoutError: If the page does not settle within ``timeout_s``.
            SECaptureRefusedError: If the page shows real-looking personal data.
            SECaptureError: If the browser fails to take the screenshot.
        """
        self._refuse_unsupported(request)
        browser, playwright = self.browser, self.playwright
        if browser is None or playwright is None:
            self.logger.error("The browser is not launched.")
            raise SECaptureUnavailableError(self.UNAVAILABLE_CAUSE, self.UNAVAILABLE_ACTION)
        started = time.monotonic()
        output = Path(request.output)
        blocked: List[str] = []
        options = self._context_options(request, playwright)
        context = await browser.new_context(**options, service_workers="block", bypass_csp=True)  # type: ignore[arg-type]
        try:
            await context.route("**/*", partial(self._route, blocked))
            await context.route_web_socket("**/*", partial(self._route_socket, blocked))
            await context.clock.set_fixed_time(request.clock)
            await context.add_init_script(self.SEED_SCRIPT)
            page = await self._open(context, request)
            await self._shoot(page, request)
        except Exception as error:
            self._discard(output)
            self.logger.error("The capture of %s failed (%s).", request.screen, type(error).__name__)
            raise
        finally:
            await context.close()
        width, height = self._png_size(output)
        result = CaptureResult(
            output=request.output,
            width_px=width,
            height_px=height,
            digest=self._digest(output),
            browser=f"chromium {browser.version}",
            system=platform.system().lower(),
            duration_ms=int((time.monotonic() - started) * 1000),
            blocked_requests=blocked,
        )
        self.logger.info("Captured %s at %d x %d pixels.", request.screen, width, height)
        return result
