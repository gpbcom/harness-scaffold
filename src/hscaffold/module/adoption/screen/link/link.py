from __future__ import annotations

# Standard library imports
from http.client import HTTPConnection, HTTPException, HTTPMessage, HTTPSConnection
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple, Type
from urllib.parse import quote, urljoin, urlsplit

# First-party imports
from hscaffold.module.adoption.screen.link.anchor.anchor import AnchorParser


class ScreenLinks:
    """Follow the links of a page of the running application that stay on its origin (UC-F10-06, step 6).

    Attributes:
        HTML_TYPE (ClassVar[str]): The only content type whose links are read.
        ENCODING (ClassVar[str]): The encoding of a page that names none, or an unknown one.
        SAFE_CHARACTERS (ClassVar[str]): The characters of a route that are not percent-encoded.
        DEFAULT_PORTS (ClassVar[Dict[str, int]]): The port of each scheme when an address names none.
        CONNECTIONS (ClassVar[Dict[str, Type[HTTPConnection]]]): The connection of each scheme requested.
        REDIRECT_CODES (ClassVar[Tuple[int, ...]]): The HTTP statuses that name another address.
        REDIRECT_MAX (ClassVar[int]): The most redirects followed for one page.
        base_url (str): The address of the application, without a final ``/``.
        timeout_s (int): The longest wait for the application, in seconds.
        logger (Logger): The logger of the follower.

    Notes:
        - **No credential is ever sent**: ``http.client`` adds no authentication, cookie or proxy of its own, and a
          user written in an address is dropped.
        - **No request leaves the origin**: a redirect is followed only when it stays on it.
    """

    HTML_TYPE: ClassVar[str] = "text/html"
    ENCODING: ClassVar[str] = "utf-8"
    SAFE_CHARACTERS: ClassVar[str] = "/%:@!$&'()*+,;=-._~?"
    DEFAULT_PORTS: ClassVar[Dict[str, int]] = {"http": 80, "https": 443}
    REDIRECT_CODES: ClassVar[Tuple[int, ...]] = (301, 302, 303, 307, 308)
    REDIRECT_MAX: ClassVar[int] = 5
    CONNECTIONS: ClassVar[Dict[str, Type[HTTPConnection]]] = {"http": HTTPConnection, "https": HTTPSConnection}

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

    def _answer(self, address: str) -> Tuple[int, HTTPMessage, bytes]:
        """Send one GET request, with no header of our own.

        Args:
            address (str): The full address.

        Returns:
            Tuple[int, HTTPMessage, bytes]: The HTTP status, the headers and the body.

        Raises:
            KeyError: If the scheme is not ``http`` or ``https``.
            ValueError: If the address is no address.
            OSError: If there is no connection or no answer in time.
            HTTPException: If the answer is no HTTP answer.
        """
        scheme, host, port = self._origin(address)
        parts = urlsplit(address)
        target = f"{parts.path or '/'}?{parts.query}" if parts.query else parts.path or "/"
        connection = self.CONNECTIONS[scheme](host, port, timeout=self.timeout_s)
        try:
            connection.request("GET", target)
            response = connection.getresponse()
            self.logger.debug("The application answered with the status %d.", response.status)
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def _fetch(self, route: str) -> Optional[Tuple[str, str]]:
        """Get one page, following the redirects that stay on the origin.

        Args:
            route (str): The route of the page.

        Returns:
            Optional[Tuple[str, str]]: The address and the text of the page, ``None`` when there is no HTML page.
        """
        address = self.base_url + quote(route, safe=self.SAFE_CHARACTERS)
        for _ in range(self.REDIRECT_MAX + 1):
            try:
                status, headers, body = self._answer(address)
            except (KeyError, OSError, ValueError, HTTPException) as error:
                self.logger.warning("Followed no link of %s: %s.", route, type(error).__name__)
                return None
            location = headers.get("Location")
            if status in self.REDIRECT_CODES and location:
                target = self._resolved(address, location)
                if target is not None:
                    self.logger.debug("Following a redirect of %s.", route)
                    address = target.split("#")[0]
                    continue
            if status != 200:
                self.logger.warning("Followed no link of %s: HTTP status %d.", route, status)
                return None
            if headers.get_content_type() != self.HTML_TYPE:
                self.logger.warning("Followed no link of %s: it is no HTML page.", route)
                return None
            charset = headers.get_content_charset() or self.ENCODING
            try:
                return address, body.decode(charset, errors="replace")
            except LookupError:
                self.logger.debug("The page %s names an unknown encoding.", route)
                return address, body.decode(self.ENCODING, errors="replace")
        self.logger.warning("Followed no link of %s: too many redirects.", route)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def links_of(self, route: str) -> List[str]:
        """Give the paths a page links to on the same scheme, host and port.

        Args:
            route (str): The route of the page, starting with ``/``.

        Returns:
            List[str]: The paths, sorted and unique, without query and fragment, none when the page cannot be read.
        """
        fetched = self._fetch(route)
        if fetched is None:
            return []
        page, text = fetched
        parser = AnchorParser()
        parser.feed(text)
        parser.close()
        addresses = [self._resolved(page, href) for href in parser.hrefs]
        paths = sorted({urlsplit(address).path or "/" for address in addresses if address is not None})
        self.logger.info("Found %d links on %s.", len(paths), route)
        return paths
