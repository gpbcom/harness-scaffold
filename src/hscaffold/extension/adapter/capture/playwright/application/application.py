from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple
from urllib.parse import urljoin, urlsplit

# Third-party imports
from playwright.async_api import APIResponse, Error, Route, WebSocketRoute

# First-party imports
from hscaffold.extension.adapter.capture.playwright.render.render import PageRender
from hscaffold.model.extension.adapter.capture.exception import SECaptureTargetUnreachableError


class ApplicationRoute:
    """Route the requests of a running application: only its scheme, host and port are reached.

    Attributes:
        DEFAULT_PORTS (ClassVar[Dict[str, int]]): The port of a URL that names none, by scheme.
        REDIRECT_STATUSES (ClassVar[FrozenSet[int]]): The statuses that send the browser to another address.
        REDIRECTS_MAX (ClassVar[int]): The most redirects one request follows.
        base_url (str): The address of the application.
        blocked_requests (List[str]): The requests that were aborted or closed.
        logger (Logger): Logger instance.

    Notes:
        - **Only the application's scheme, host and port are reached**, redirects included.
        - **The browser follows a redirect without asking the route**, so the route walks the chain before it lets
          the browser follow it, and each later hop is asked twice.
        - **Service workers must be blocked by the context**, since they do not go through the route.
        - One instance per context.
    """

    DEFAULT_PORTS: ClassVar[Dict[str, int]] = {"http": 80, "https": 443, "ws": 80, "wss": 443}
    REDIRECT_STATUSES: ClassVar[FrozenSet[int]] = frozenset({301, 302, 303, 307, 308})
    REDIRECTS_MAX: ClassVar[int] = 20

    def __init__(self, base_url: str, logger: Optional[Logger] = None) -> None:
        """Create the routing of one context.

        Args:
            base_url (str): The address of the application.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.base_url = base_url
        self.blocked_requests: List[str] = []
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

    def _allows(self, url: str) -> bool:
        """Tell whether a request may go through.

        Args:
            url (str): The URL of a request.

        Returns:
            bool: ``True`` for a local scheme and for the origin of the application.
        """
        local = urlsplit(url).scheme in PageRender.LOCAL_SCHEMES
        allowed = local or self._origin(url) == self._origin(self.base_url)
        self.logger.debug("Judged a request: allowed is %s.", allowed)
        return allowed

    def _block(self, url: str) -> None:
        """Name a request that does not go through.

        Args:
            url (str): The URL of the request.
        """
        self.blocked_requests.append(url)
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
            if not self._allows(url):
                self.logger.debug("A redirect leaves the application.")
                return url
            response = await route.fetch(url=url, method="GET", max_redirects=0, timeout=0)
        self.logger.error("A request redirects more than %d times.", self.REDIRECTS_MAX)
        raise SECaptureTargetUnreachableError(
            "A request of the application redirects too many times.", "Fix the redirect loop of the application."
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def forward(self, route: Route) -> None:
        """Let a request of the application through and abort and name any other.

        Args:
            route (Route): The intercepted request.
        """
        url = route.request.url
        try:
            if not self._allows(url):
                self._block(url)
                await route.abort()
                return
            response = await route.fetch(max_redirects=0, timeout=0)
            foreign = await self._foreign_redirect(route, response)
            if foreign is None:
                await route.fulfill(response=response)
                return
            self._block(foreign)
            await route.abort()
        except (Error, SECaptureTargetUnreachableError) as error:
            self.logger.warning("A request failed (%s).", type(error).__name__)
            await route.abort()

    async def refuse_socket(self, socket: WebSocketRoute) -> None:
        """Close a WebSocket, whose scheme is never the application's, and name it.

        Args:
            socket (WebSocketRoute): The intercepted WebSocket, not connected to any server.
        """
        self._block(socket.url)
        await socket.close()
        self.logger.debug("Closed a WebSocket before it reached a server.")
