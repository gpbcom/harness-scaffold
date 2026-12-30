from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from playwright.async_api import ConsoleMessage, Error, Page, Request, Route

# First-party imports
from hscaffold.model.module.spec.mockup.render.render import MockupRender


class PageRender:
    """Collect the console errors and the requests of one page, and keep it on the machine.

    Attributes:
        LOCAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes that stay on the machine.
        console_errors (List[str]): The console errors and uncaught errors of the page.
        failed_requests (List[str]): The local requests that failed.
        blocked_requests (List[str]): The requests that were aborted before they left the machine.
        logger (Logger): Logger instance.

    Notes:
        - **Requests that leave the machine are aborted and named, never sent.**
        - One instance per page, so that pages opened at once share nothing.
    """

    LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the collector of one page.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.console_errors: List[str] = []
        self.failed_requests: List[str] = []
        self.blocked_requests: List[str] = []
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def attach(self, page: Page) -> None:
        """Listen to what a page reports.

        Args:
            page (Page): The page, before it opens anything.
        """
        page.on("console", self._on_console)
        page.on("pageerror", self._on_page_error)
        page.on("requestfailed", self._on_request_failed)
        self.logger.debug("Listening to a page.")

    def note(self, message: str) -> None:
        """Keep an error met while the page was opened.

        Args:
            message (str): The error.
        """
        self.console_errors.append(message)
        self.logger.debug("Kept an error of the page.")

    def report(self, path: Path) -> MockupRender:
        """Give what the page of a file reported.

        Args:
            path (Path): The mock-up file.

        Returns:
            MockupRender: What the page reported.
        """
        render = MockupRender(
            path=str(path),
            console_errors=list(self.console_errors),
            failed_requests=list(self.failed_requests),
            blocked_requests=list(self.blocked_requests),
        )
        self.logger.info("Rendered %s, clean: %s.", path, render.is_clean)
        return render

    async def intercept(self, route: Route) -> None:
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
