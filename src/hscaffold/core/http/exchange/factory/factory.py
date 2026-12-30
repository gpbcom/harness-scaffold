from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# First-party imports
from hscaffold.core.http.exchange.exchange import HttpExchange
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.http.request.request import HttpRequest


class HttpExchangeFactory(RunnableFactory[HttpExchange]):
    """Build the exchanges of one HTTP request.

    Attributes:
        request (HttpRequest): The request, validated at construction.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        method: str,
        address: str,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[bytes] = None,
        timeout_s: float = 30.0,
        trust_env: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            method (str): The method, in any case.
            address (str): Where the request is sent.
            headers (Optional[Dict[str, str]]): The headers, by name.
            body (Optional[bytes]): The bytes sent, if any.
            timeout_s (float): How long the request may take, in seconds.
            trust_env (bool): Whether the proxy and certificate variables of the environment apply.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.

        Raises:
            SEInvalidHttpRequestException: If a value of the request is refused.
        """
        super().__init__()
        self.request = HttpRequest.model_validate(
            {
                "method": method,
                "address": address,
                "headers": headers,
                "body": body,
                "timeout_s": timeout_s,
                "trust_env": trust_env,
            }
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> HttpExchange:
        """Build a new exchange of the request.

        Returns:
            HttpExchange: The exchange, not initialised.
        """
        self.logger.debug("Creating an HTTP exchange.")
        return HttpExchange(self.request)
