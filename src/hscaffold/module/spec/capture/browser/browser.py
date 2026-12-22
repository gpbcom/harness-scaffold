from __future__ import annotations

# Standard library imports
import hashlib
import platform
import struct
import time
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple
from urllib.parse import urlsplit

# Third-party imports
from playwright.async_api import (
    Browser,
    BrowserContext,
    Error,
    Page,
    Playwright,
    Route,
    async_playwright,
)
from playwright.async_api import (
    TimeoutError as PlaywrightTimeoutError,
)
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.capture import Capture
from hscaffold.module.spec.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTargetUnreachableError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan


class BrowserCapture(Capture):
    """Photograph mock-ups in a headless Chromium driven by Playwright, with stable bytes.

    Attributes:
        LOCAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes that stay on the machine.
        UNAVAILABLE_CAUSE (ClassVar[str]): The cause of a missing browser.
        UNAVAILABLE_ACTION (ClassVar[str]): The action a missing browser suggests.
        LAUNCH_ARGS (ClassVar[Tuple[str, ...]]): The Chromium options that fix the rendering.
        MOBILE_DEVICE (ClassVar[str]): The Playwright device descriptor that gives the mobile user agent.
        SEED_SCRIPT (ClassVar[str]): The script that seeds ``Math.random``.
        STYLE (ClassVar[str]): The style that turns off animations and transitions and hides the caret.
        executable (Optional[str]): The Chromium executable to launch, or ``None`` for Playwright's own.
        playwright (Optional[Playwright]): The Playwright driver, set by ``initialize``.
        browser (Optional[Browser]): The launched Chromium, set by ``initialize``.
        logger (Logger): Logger instance.

    Notes:
        - **Requests that leave the machine are aborted and named in the result, never sent.**
        - **A page that shows real-looking personal data is refused and no file is written** (BR-F10-06).
        - Built only by ``BrowserCaptureFactory``.
        - One new context per request, so captures that run at once share nothing but the browser.
    """

    LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
    UNAVAILABLE_CAUSE: ClassVar[str] = "No browser found for the capture: the headless Chromium of Playwright."
    UNAVAILABLE_ACTION: ClassVar[str] = "Install it with `playwright install chromium`, or run `hscaffold doctor`."
    LAUNCH_ARGS: ClassVar[Tuple[str, ...]] = ("--font-render-hinting=none",)
    MOBILE_DEVICE: ClassVar[str] = "iPhone 13"
    SEED_SCRIPT: ClassVar[str] = (
        "(() => { let s = 123456789;"
        " Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s);"
        " t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();"
    )
    STYLE: ClassVar[str] = (
        "*, *::before, *::after { animation: none !important; transition: none !important;"
        " caret-color: transparent !important; scroll-behavior: auto !important; }"
    )

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        executable: Optional[str] = None,
        limit: int = 1,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the browser capture.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take, in order.
            executable (Optional[str]): The Chromium executable to launch, or ``None`` for Playwright's own.
            limit (int): The most captures that run at once.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(requests, limit)
        self.executable = executable
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_local(self, url: str) -> bool:
        """Tell whether a URL stays on the machine.

        Args:
            url (str): The URL of a request.

        Returns:
            bool: ``True`` when its scheme is one of ``LOCAL_SCHEMES``.
        """
        return urlsplit(url).scheme in self.LOCAL_SCHEMES

    def _color_scheme(self, theme: str) -> str:
        """Give the colour scheme of a theme.

        Args:
            theme (str): The theme of the request.

        Returns:
            str: ``dark`` or ``light`` for the themes of that name, ``no-preference`` for any other.
        """
        scheme = theme if theme in ("dark", "light") else "no-preference"
        self.logger.debug("The theme is judged %s.", scheme)
        return scheme

    def _png_size(self, path: Path) -> Tuple[int, int]:
        """Read the size of a PNG from its header.

        Args:
            path (Path): The PNG file.

        Returns:
            Tuple[int, int]: The width and height in pixels.
        """
        header = path.read_bytes()[:24]
        width, height = struct.unpack(">II", header[16:24])
        self.logger.debug("Read a PNG header of %d x %d pixels.", width, height)
        return width, height

    def _digest(self, path: Path) -> str:
        """Hash a file.

        Args:
            path (Path): The file.

        Returns:
            str: ``sha256:`` and the hexadecimal digest of its bytes.
        """
        digest = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
        self.logger.debug("Hashed %s.", path)
        return digest

    def _discard(self, path: Path) -> None:
        """Remove a partial output, if any.

        Args:
            path (Path): The file that must not stay.
        """
        path.unlink(missing_ok=True)
        self.logger.debug("Removed any partial output %s.", path)

    def _context_options(self, request: CaptureRequest, playwright: Playwright) -> Dict[str, JsonValue]:
        """Build the options of the context of one request.

        Args:
            request (CaptureRequest): The request.
            playwright (Playwright): The driver, which knows the device descriptors.

        Returns:
            Dict[str, JsonValue]: The options of ``Browser.new_context``.
        """
        device = request.device
        options: Dict[str, JsonValue] = {
            "viewport": {"width": device.width_px, "height": device.height_px},
            "device_scale_factor": device.scale_factor,
            "is_mobile": device.mobile,
            "has_touch": device.mobile,
            "color_scheme": self._color_scheme(request.theme),
            "reduced_motion": "reduce",
            "locale": request.locale,
            "timezone_id": request.timezone,
        }
        if device.mobile:
            options["user_agent"] = playwright.devices[self.MOBILE_DEVICE]["user_agent"]
        self.logger.debug("Built the context options of a %s device.", device.name)
        return options

    def _refuse_unsupported(self, request: CaptureRequest) -> None:
        """Refuse a request this tool cannot photograph.

        Args:
            request (CaptureRequest): The request.

        Raises:
            SECaptureUnsupportedInterfaceError: If the kind, the engine and the origin do not fit.
        """
        if not self.capabilities().fits(request.kind, request.engine, request.origin):
            self.logger.error("The kind %s on the engine %s is not captured.", request.kind, request.engine)
            raise SECaptureUnsupportedInterfaceError(
                f"The browser capture cannot photograph a {request.kind} interface on {request.engine}.",
                "Use a capture tool that lists this kind and this engine.",
            )

    async def _route(self, blocked: List[str], route: Route) -> None:
        """Let a local request through and abort and name any other.

        Args:
            blocked (List[str]): The blocked URLs of the capture, which this adds to.
            route (Route): The intercepted request.
        """
        url = route.request.url
        if self._is_local(url):
            await route.continue_()
            return
        blocked.append(url)
        self.logger.warning("Request blocked: %s", url)
        await route.abort()

    async def _open(self, context: BrowserContext, request: CaptureRequest) -> Page:
        """Open the target in a page of the context and wait until it is stable.

        Args:
            context (BrowserContext): The context of the request.
            request (CaptureRequest): The request.

        Returns:
            Page: The page, loaded, with its fonts ready.

        Raises:
            SECaptureTimeoutError: If the page does not settle in time.
            SECaptureTargetUnreachableError: If the browser cannot open the target.
        """
        timeout_ms = request.timeout_s * 1000
        page = await context.new_page()
        page.set_default_timeout(timeout_ms)
        try:
            await page.goto(Path(request.target).resolve().as_uri(), wait_until="load", timeout=timeout_ms)
            await page.add_style_tag(content=self.STYLE)
            await page.evaluate("document.fonts.ready.then(() => true)")
        except PlaywrightTimeoutError as error:
            self.logger.error("The page did not settle within %d s.", request.timeout_s)
            raise SECaptureTimeoutError(
                f"The page of {request.screen} did not settle within {request.timeout_s} s.",
                "Raise the capture time limit or simplify the page.",
            ) from error
        except Error as error:
            self.logger.error("Cannot open the target (%s).", type(error).__name__)
            raise SECaptureTargetUnreachableError(
                f"The browser cannot open the target of {request.screen}.",
                "Check that the mock-up file is a page the browser can load.",
            ) from error
        return page

    async def _shoot(self, page: Page, request: CaptureRequest) -> None:
        """Refuse a page with real-looking personal data, then write its screenshot.

        Args:
            page (Page): The loaded page.
            request (CaptureRequest): The request.

        Raises:
            SECaptureRefusedError: If the page shows real-looking personal data.
            SECaptureTimeoutError: If the screenshot is not taken in time.
            SECaptureError: If the browser fails to take it.
        """
        findings = PrivacyScan().scan(await page.content())
        if findings:
            self.logger.error("The page of %s shows %d real-looking personal data.", request.screen, len(findings))
            raise SECaptureRefusedError(
                f"The page of {request.screen} shows real-looking personal data.",
                "Replace it with fictional data in the mock-up.",
            )
        output = Path(request.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        try:
            await page.screenshot(path=str(output), type="png", scale="device", animations="disabled", caret="hide")
        except PlaywrightTimeoutError as error:
            self.logger.error("The screenshot was not taken within %d s.", request.timeout_s)
            raise SECaptureTimeoutError(
                f"The screenshot of {request.screen} was not taken within {request.timeout_s} s.",
                "Raise the capture time limit or simplify the page.",
            ) from error
        except Error as error:
            self.logger.error("The screenshot failed (%s).", type(error).__name__)
            raise SECaptureError(
                f"The browser failed to take the screenshot of {request.screen}.",
                "Run the capture again, or run `hscaffold doctor`.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def capabilities(self) -> CaptureCapabilities:
        """Describe what this tool can photograph.

        Returns:
            CaptureCapabilities: Version 1.0, the three kinds, the browser, Electron and Tauri engines, mock-ups.
        """
        return CaptureCapabilities(
            version_major=self.VERSION_MAJOR,
            version_minor=self.VERSION_MINOR,
            kinds=[InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB],
            engines=[InterfaceEngine.BROWSER, InterfaceEngine.ELECTRON, InterfaceEngine.TAURI],
            origins=[CaptureOrigin.MOCK_UP],
            features=[],
        )

    async def initialize(self) -> None:
        """Start Playwright and launch a headless Chromium.

        Raises:
            SECaptureUnavailableError: If the executable does not exist or Chromium cannot launch.
        """
        if self.executable is not None and not Path(self.executable).exists():
            self.logger.error("The browser executable %s does not exist.", self.executable)
            raise SECaptureUnavailableError(self.UNAVAILABLE_CAUSE, self.UNAVAILABLE_ACTION)
        self.playwright = await async_playwright().start()
        try:
            self.browser = await self.playwright.chromium.launch(
                headless=True, executable_path=self.executable, args=list(self.LAUNCH_ARGS)
            )
        except Error as error:
            self.logger.error("Cannot launch Chromium (%s).", type(error).__name__)
            raise SECaptureUnavailableError(self.UNAVAILABLE_CAUSE, self.UNAVAILABLE_ACTION) from error
        self.logger.debug("Launched a headless Chromium.")

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        """Take one screenshot in a new context.

        Args:
            request (CaptureRequest): What to photograph and how.

        Returns:
            CaptureResult: The PNG written, its size and digest, and the requests blocked.

        Raises:
            SECaptureUnsupportedInterfaceError: If the tool cannot photograph this kind, engine and origin.
            SECaptureUnavailableError: If the browser is not launched.
            SECaptureTargetUnreachableError: If the target does not exist or cannot be opened.
            SECaptureTimeoutError: If the page does not settle within ``timeout_s``.
            SECaptureRefusedError: If the page shows real-looking personal data.
            SECaptureError: If the browser fails to take the screenshot.
        """
        self._refuse_unsupported(request)
        browser, playwright = self.browser, self.playwright
        if browser is None or playwright is None:
            self.logger.error("The browser is not launched.")
            raise SECaptureUnavailableError(self.UNAVAILABLE_CAUSE, self.UNAVAILABLE_ACTION)
        if not Path(request.target).is_file():
            self.logger.error("The target of %s does not exist.", request.screen)
            raise SECaptureTargetUnreachableError(
                f"The target of {request.screen} does not exist.", "Generate the mock-up before the capture."
            )
        started = time.monotonic()
        output = Path(request.output)
        blocked: List[str] = []
        context = await browser.new_context(**self._context_options(request, playwright))  # type: ignore[arg-type]
        try:
            await context.route("**/*", partial(self._route, blocked))
            await context.clock.set_fixed_time(request.clock)
            await context.add_init_script(self.SEED_SCRIPT)
            page = await self._open(context, request)
            await self._shoot(page, request)
        except Exception:
            self._discard(output)
            self.logger.error("The capture of %s failed.", request.screen)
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

    async def close(self) -> None:
        """Close the browser and Playwright, never raising, safe after a partial ``initialize`` and twice."""
        browser, playwright = self.browser, self.playwright
        self.browser = None
        self.playwright = None
        try:
            if browser is not None:
                await browser.close()
        except Error as error:
            self.logger.warning("Cannot close the browser (%s).", type(error).__name__)
        try:
            if playwright is not None:
                await playwright.stop()
        except Error as error:
            self.logger.warning("Cannot stop Playwright (%s).", type(error).__name__)
        self.logger.debug("Closed the browser.")
