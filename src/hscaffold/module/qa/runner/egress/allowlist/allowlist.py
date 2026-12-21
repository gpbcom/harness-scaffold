from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.module.qa.runner.exception import SEQaRunnerAllowlistUnreadable


class EgressAllowlist:
    """The hosts the isolated runner may reach, read from the allowlist file and the run's extra hosts.

    Attributes:
        DEFAULT (ClassVar[Tuple[str, ...]]): The shipped file, relative to the folder ``module/qa/runner/``.
        DEFAULT_PORT (ClassVar[int]): The port of a secure connection, the one a bare host stands for first.
        PORT_MIN (ClassVar[int]): The lowest valid port.
        PORT_MAX (ClassVar[int]): The highest valid port.
        path (Path): The file that is read.
        extra (Tuple[str, ...]): The hosts the run adds after the file's.
        logger (Logger): The logger of the allowlist.
    """

    DEFAULT: ClassVar[Tuple[str, ...]] = ("image", "egress-allowlist.txt")
    DEFAULT_PORT: ClassVar[int] = 443
    PORT_MIN: ClassVar[int] = 1
    PORT_MAX: ClassVar[int] = 65535

    def __init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None:
        """Create the allowlist.

        Args:
            path (Optional[Path]): The file to read, or ``None`` for the shipped one.
            extra (Sequence[str]): The hosts the run adds, written as the file's entries.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.path = path if path else Path(__file__).resolve().parents[2].joinpath(*self.DEFAULT)
        self.extra = tuple(extra)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry(self, text: str) -> str:
        """Validate and normalise one entry.

        Args:
            text (str): The entry, without comment.

        Returns:
            str: The entry in lower case.

        Raises:
            SEQaRunnerAllowlistUnreadable: If the entry is not a host or a host with a valid port.
        """
        entry = text.strip().lower()
        host, separator, port = entry.partition(":")
        valid = bool(host) and not any(character.isspace() for character in entry)
        valid = valid and "://" not in entry and "/" not in entry
        if valid and separator:
            valid = port.isdigit() and self.PORT_MIN <= int(port) <= self.PORT_MAX
        if not valid:
            self.logger.error("Invalid allowlist entry %r.", entry)
            raise SEQaRunnerAllowlistUnreadable(
                f"Invalid allowlist entry: {entry!r}.",
                "Write each entry as host or host:port, with a port from 1 to 65535.",
            )
        return entry

    def _lines(self) -> List[str]:
        """Read the entries of the file.

        Returns:
            List[str]: The non-blank lines, without comments.

        Raises:
            SEQaRunnerAllowlistUnreadable: If the file is missing or unreadable.
        """
        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read the allowlist: %s.", type(error).__name__)
            raise SEQaRunnerAllowlistUnreadable(
                f"Cannot read the egress allowlist {self.path}.",
                "Check that the file exists and is readable.",
            ) from error
        lines = [line.partition("#")[0].strip() for line in text.splitlines()]
        return [line for line in lines if line]

    ############################
    # Publicly Exposed Methods #
    ############################

    def hosts(self) -> List[str]:
        """List the allowed entries.

        Returns:
            List[str]: The file's entries then the extra ones, lower-cased, without duplicates.

        Raises:
            SEQaRunnerAllowlistUnreadable: If the file is unreadable or an entry is invalid.
        """
        entries: List[str] = []
        for text in [*self._lines(), *self.extra]:
            entry = self._entry(text)
            if entry not in entries:
                entries.append(entry)
        self.logger.debug("Read %d allowlist entries.", len(entries))
        return entries

    def allows(self, host: str, port: int) -> bool:
        """Tell whether a destination may be reached.

        Args:
            host (str): The host name or address.
            port (int): The port.

        Returns:
            bool: True when ``host:port`` or the bare host is listed.

        Raises:
            SEQaRunnerAllowlistUnreadable: If the file is unreadable or an entry is invalid.
        """
        entries = self.hosts()
        name = host.strip().lower()
        allowed = f"{name}:{port}" in entries or name in entries
        self.logger.debug("Egress to %s:%d is %s.", name, port, "allowed" if allowed else "not allowed")
        return allowed
