from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# Third-party imports
import httpx

# First-party imports
from hscaffold.core.http.exception import SEHttpError, SEHttpUnreachable
from hscaffold.core.http.exchange.filter.filter import HttpExchangeFilter
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.core.http.request.request import HttpRequest


class HttpExchange(AsyncRunnable):
    """The one runnable that sends one HTTP request once.

    Attributes:
        request (HttpRequest): The request sent.
        status (int): The status of the answer, 0 until ``run`` gets one.
        headers (Dict[str, str]): The headers of the answer by lower-case name, empty until then.
        body (bytes): The body of the answer, empty until then.
        client (Optional[httpx.AsyncClient]): The client, None before ``initialize`` and after ``close``.
        logger (Logger): Logger instance.

    Notes:
        - **Never logs or puts in an error the address, a header or the body.**
        - Every status is an answer, and a redirect is not followed.
    """

    def __init__(self, request: HttpRequest, logger: Optional[Logger] = None) -> None:
        """Create the exchange.

        Args:
            request (HttpRequest): The request to send.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.request = request
        self.status = 0
        self.headers: Dict[str, str] = {}
        self.body = b""
        self.client: Optional[httpx.AsyncClient] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Open the client."""
        self.client = httpx.AsyncClient(
            timeout=self.request.timeout_s, follow_redirects=False, trust_env=self.request.trust_env
        )
        self.logger.debug("Opened the HTTP client.")

    async def run(self) -> None:
        """Send the request once and read the whole answer.

        Raises:
            SEHttpError: If the exchange is not initialised.
            SEHttpUnreachable: If the request gets no answer.
        """
        method = self.request.method.value.upper()
        if self.client is None:
            self.logger.error("Cannot send the %s request before the exchange is initialised.", method)
            raise SEHttpError("The HTTP exchange is not initialised.", "Initialise it before running it.")
        try:
            with HttpExchangeFilter():
                response = await self.client.request(
                    method,
                    httpx.URL(self.request.address).copy_with(userinfo=b""),
                    headers=[(entry.key, entry.value) for entry in self.request.headers],
                    content=self.request.body,
                )
        except (httpx.RequestError, httpx.InvalidURL) as error:
            name = type(error).__name__
            self.logger.error("The %s request got no answer: %s.", method, name)
            raise SEHttpUnreachable(
                f"The HTTP request got no answer: {name}.",
                "Check the network and the address, then try again.",
            ) from error
        self.status = response.status_code
        self.headers = {name.lower(): response.headers[name] for name in response.headers}
        self.body = response.content
        self.logger.info("Sent the %s request: status %d.", method, self.status)

    async def close(self) -> None:
        """Close the client, if one is open."""
        client, self.client = self.client, None
        if client is not None:
            await client.aclose()
            self.logger.debug("Closed the HTTP client.")
