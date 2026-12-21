from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple
from urllib.parse import urlsplit

# Third-party imports
from playwright.async_api import (
    Browser,
    BrowserContext,
    ConsoleMessage,
    Error,
    Playwright,
    Request,
    Route,
    async_playwright,
)
from playwright.async_api import (
    TimeoutError as PlaywrightTimeoutError,
)

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.spec.mockup.render.render import MockupRender
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing


class MockupBrowser(AsyncRunnable):
    """Open mock-up files in a headless Chromium and collect what the pages report.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time allowed to load one file, in seconds.
        LOCAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes that stay on the machine.
        MISSING_CAUSE (ClassVar[str]): The cause of a missing browser.
        MISSING_ACTION (ClassVar[str]): The action a missing browser suggests.
        paths (List[Path]): The mock-up files to open, in order.
        executable (Optional[str]): The Chromium executable to launch, or ``None`` for Playwright's own.
        renders (List[MockupRender]): One render per path, empty until ``run`` ends.
        console_errors (List[str]): The console errors of the page being opened.
        failed_requests (List[str]): The failed local requests of the page being opened.
        blocked_requests (List[str]): The blocked requests of the page being opened.
        playwright (Optional[Playwright]): The Playwright driver, set by ``initialize``.
        browser (Optional[Browser]): The launched Chromium, set by ``initialize``.
        logger (Logger): Logger instance.

    Notes:
        - **Requests that leave the machine are aborted and named in the render, never sent.**
        - Built only by ``MockupBrowserFactory``.
        - The page lists are reset for each path, since the files are opened one after the other.
    """

    TIMEOUT_S: ClassVar[int] = 30
    LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
    MISSING_CAUSE: ClassVar[str] = "No browser found for the capture."
    MISSING_ACTION: ClassVar[str] = "Run `hscaffold doctor` to see how to install it."

    def __init__(
        self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the browser runnable.

        Args:
            paths (Sequence[Path]): The mock-up files to open, in order.
            executable (Optional[str]): The Chromium executable to launch, or ``None`` for Playwright's own.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.paths: List[Path] = list(paths)
        self.executable = executable
        self.renders: List[MockupRender] = []
        self.console_errors: List[str] = []
        self.failed_requests: List[str] = []
        self.blocked_requests: List[str] = []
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

    def _on_console(self, message: ConsoleMessage) -> None:
        """Keep a console message of type ``error``.

        Args:
            message (ConsoleMessage): The console message of the page.
        """
        if message.type == "error":
            self.console_errors.append(message.text)
            self.logger.debug("Console error: %s", message.text)

    def _on_page_error(self, error: Error) -> None:
        """Keep an uncaught error of the page.

        Args:
            error (Error): The error the page threw.
        """
        self.console_errors.append(error.message)
        self.logger.debug("Page error: %s", error.message)

    def _on_request_failed(self, request: Request) -> None:
        """Keep a local request that failed, not the ones that were aborted.

        Args:
            request (Request): The failed request.
        """
        if self._is_local(request.url):
            self.failed_requests.append(request.url)
            self.logger.warning("Request failed: %s", request.url)

    async def _route(self, route: Route) -> None:
        """Let a local request through and abort and name any other.

        Args:
            route (Route): The intercepted request.
        """
        url = route.request.url
        if self._is_local(url):
            await route.continue_()
            return
        self.blocked_requests.append(url)
        self.logger.warning("Request blocked: %s", url)
        await route.abort()

    async def _render(self, browser: Browser, path: Path) -> MockupRender:
        """Open one file in a new context and collect what the page reports.

        Args:
            browser (Browser): The launched browser.
            path (Path): The mock-up file.

        Returns:
            MockupRender: What the page reported.
        """
        self.console_errors = []
        self.failed_requests = []
        self.blocked_requests = []
        self.logger.debug("Opening %s.", path)
        context: BrowserContext = await browser.new_context()
        try:
            await context.route("**/*", self._route)
            page = await context.new_page()
            page.on("console", self._on_console)
            page.on("pageerror", self._on_page_error)
            page.on("requestfailed", self._on_request_failed)
            try:
                await page.goto(path.resolve().as_uri(), wait_until="load", timeout=self.TIMEOUT_S * 1000)
            except PlaywrightTimeoutError:
                self.logger.warning("Timed out after %d s on %s.", self.TIMEOUT_S, path)
                self.console_errors.append(f"Timed out after {self.TIMEOUT_S} s.")
            except Error as error:
                self.logger.warning("Cannot open %s (%s).", path, type(error).__name__)
                self.console_errors.append(error.message)
        finally:
            await context.close()
        render = MockupRender(
            path=str(path),
            console_errors=list(self.console_errors),
            failed_requests=list(self.failed_requests),
            blocked_requests=list(self.blocked_requests),
        )
        self.logger.info("Rendered %s, clean: %s.", path, render.is_clean)
        return render

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Start Playwright and launch a headless Chromium.

        Raises:
            SESpecMockupBrowserMissing: If the executable does not exist or Chromium is not installed.
        """
        if self.executable is not None and not Path(self.executable).exists():
            self.logger.error("The browser executable %s does not exist.", self.executable)
            raise SESpecMockupBrowserMissing(self.MISSING_CAUSE, self.MISSING_ACTION)
        self.playwright = await async_playwright().start()
        try:
            self.browser = await self.playwright.chromium.launch(headless=True, executable_path=self.executable)
        except Error as error:
            self.logger.error("Cannot launch Chromium (%s).", type(error).__name__)
            raise SESpecMockupBrowserMissing(self.MISSING_CAUSE, self.MISSING_ACTION) from error
        self.logger.debug("Launched a headless Chromium.")

    async def run(self) -> None:
        """Open every file in order and append one render each to ``renders``."""
        browser = self.browser
        if browser is None:
            self.logger.warning("No browser is launched, so no file is opened.")
            return
        self.logger.debug("Opening %d files.", len(self.paths))
        for path in self.paths:
            self.renders.append(await self._render(browser, path))

    async def close(self) -> None:
        """Close the browser and Playwright, safely after a partial ``initialize`` and when called twice."""
        browser, playwright = self.browser, self.playwright
        self.browser = None
        self.playwright = None
        if browser is not None:
            await browser.close()
        if playwright is not None:
            await playwright.stop()
        self.logger.debug("Closed the browser.")
