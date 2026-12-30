from __future__ import annotations

# Standard library imports
from email.message import Message
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import quote, urljoin, urlsplit

# First-party imports
from hscaffold.core.http.exception import SEHttpError
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from hscaffold.model.core.http.request.exception import SEInvalidHttpRequestException
from hscaffold.module.adoption.screen.link.anchor.anchor import AnchorParser


class ScreenLinks:
    """Follow the links of a page of the running application that stay on its origin (UC-F10-06, step 6).

    Attributes:
        HTML_TYPE (ClassVar[str]): The only content type whose links are read.
        ENCODING (ClassVar[str]): The encoding of a page that names none, or an unknown one.
        SAFE_CHARACTERS (ClassVar[str]): The characters of a route that are not percent-encoded.
        DEFAULT_PORTS (ClassVar[Dict[str, int]]): The port of each scheme when an address names none.
        REDIRECT_CODES (ClassVar[Tuple[int, ...]]): The HTTP statuses that name another address.
        REDIRECT_MAX (ClassVar[int]): The most redirects followed for one page.
        base_url (str): The address of the application, without a final ``/``.
        timeout_s (int): The longest wait for the application, in seconds.
        logger (Logger): The logger of the follower.

    Notes:
        - **No credential is ever sent**: each exchange adds no authentication or cookie of its own, reads no proxy
          from the environment, and drops a user written in an address.
        - **No request leaves the origin**: a redirect is followed only when it stays on it.
    """

    HTML_TYPE: ClassVar[str] = "text/html"
    ENCODING: ClassVar[str] = "utf-8"
    SAFE_CHARACTERS: ClassVar[str] = "/%:@!$&'()*+,;=-._~?"
    DEFAULT_PORTS: ClassVar[Dict[str, int]] = {"http": 80, "https": 443}
    REDIRECT_CODES: ClassVar[Tuple[int, ...]] = (301, 302, 303, 307, 308)
    REDIRECT_MAX: ClassVar[int] = 5

    def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None:
        """Create the follower, without requesting anything.

        Args:
            base_url (str): The address of the application.
            timeout_s (int): The longest wait for the application, in seconds.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _origin(self, url: str) -> Tuple[str, str, Optional[int]]:
        """Give the scheme, host and port of an address.

        Args:
            url (str): The address.

        Returns:
            Tuple[str, str, Optional[int]]: The scheme, the host and the port, the port of the scheme when none.

        Raises:
            ValueError: If the port is no port number.
        """
        parts = urlsplit(url)
        port = parts.port if parts.port is not None else self.DEFAULT_PORTS.get(parts.scheme)
        self.logger.debug("Read the origin of an address.")
        return parts.scheme, parts.hostname or "", port

    def _resolved(self, page: str, href: str) -> Optional[str]:
        """Resolve a link against its page, and keep it when it stays on the origin.

        Args:
            page (str): The address of the page.
            href (str): The link as written.

        Returns:
            Optional[str]: The full address, ``None`` for another origin or a link that is no address.
        """
        try:
            address = urljoin(page, href)
            same = self._origin(address) == self._origin(self.base_url)
        except ValueError:
            self.logger.debug("Left out a link that is no address.")
            return None
        if not same:
            self.logger.debug("Left out a link to another origin.")
            return None
        return address

    def _content(self, headers: Dict[str, str]) -> Tuple[str, Optional[str]]:
        """Read the content type and the charset of an answer.

        Args:
            headers (Dict[str, str]): The headers of the answer, by lower-case name.

        Returns:
            Tuple[str, Optional[str]]: The content type in lower case without its parameters, ``""`` when none, and the
                charset, ``None`` when none.
        """
        value = headers.get("content-type")
        if value is None:
            self.logger.debug("The answer names no content type.")
            return "", None
        message = Message()
        message["content-type"] = value
        self.logger.debug("Read the content type of an answer.")
        return message.get_content_type(), message.get_content_charset()

    async def _answer(self, address: str) -> Tuple[int, Dict[str, str], bytes]:
        """Send one GET request, with no header of our own.

        Args:
            address (str): The full address.

        Returns:
            Tuple[int, Dict[str, str], bytes]: The HTTP status, the headers by lower-case name and the body.

        Raises:
            SEHttpError: If there is no answer.
            SEInvalidHttpRequestException: If the request is refused.
        """
        exchange = HttpExchangeFactory("GET", address, timeout_s=float(self.timeout_s), trust_env=False).create()
        await exchange.execute()
        self.logger.debug("The application answered with the status %d.", exchange.status)
        return exchange.status, exchange.headers, exchange.body

    async def _fetch(self, route: str) -> Optional[Tuple[str, str]]:
        """Get one page, following the redirects that stay on the origin.

        Args:
            route (str): The route of the page.

        Returns:
            Optional[Tuple[str, str]]: The address and the text of the page, ``None`` when there is no HTML page.
        """
        address = self.base_url + quote(route, safe=self.SAFE_CHARACTERS)
        for _ in range(self.REDIRECT_MAX + 1):
            try:
                status, headers, body = await self._answer(address)
            except (SEHttpError, SEInvalidHttpRequestException) as error:
                self.logger.warning("Followed no link of a page: %s.", type(error).__name__)
                return None
            location = headers.get("location")
            if status in self.REDIRECT_CODES and location:
                target = self._resolved(address, location)
                if target is not None:
                    self.logger.debug("Following a redirect.")
                    address = target.split("#")[0]
                    continue
            if status != 200:
                self.logger.warning("Followed no link of a page: HTTP status %d.", status)
                return None
            content_type, charset = self._content(headers)
            if content_type != self.HTML_TYPE:
                self.logger.warning("Followed no link of a page: it is no HTML page.")
                return None
            try:
                return address, body.decode(charset or self.ENCODING, errors="replace")
            except LookupError:
                self.logger.debug("A page names an unknown encoding.")
                return address, body.decode(self.ENCODING, errors="replace")
        self.logger.warning("Followed no link of a page: too many redirects.")
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def links_of(self, route: str) -> List[str]:
        """Give the paths a page links to on the same scheme, host and port.

        Args:
            route (str): The route of the page, starting with ``/``.

        Returns:
            List[str]: The paths, sorted and unique, without query and fragment, none when the page cannot be read.
        """
        fetched = await self._fetch(route)
        if fetched is None:
            return []
        page, text = fetched
        parser = AnchorParser()
        parser.feed(text)
        parser.close()
        addresses = [self._resolved(page, href) for href in parser.hrefs]
        paths = sorted({urlsplit(address).path or "/" for address in addresses if address is not None})
        self.logger.info("Found %d links on a page.", len(paths))
        return paths
