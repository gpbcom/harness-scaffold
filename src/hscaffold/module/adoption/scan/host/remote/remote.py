from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.module.adoption.scan.host.host import HostFinding


class RemoteReader:
    """Read the Git remote of a project, and keep only its host and path.

    Attributes:
        PREFERRED (ClassVar[str]): The name of the remote read first.
        SCP_ADDRESS (ClassVar[str]): The pattern of an address written as ``[user@]host:path``.
        root (Path): The root of the project.
        process (GitProcess): The process that runs Git.
        logger (Logger): The logger of the reader.

    Notes:
        - Only local Git commands run: ``rev-parse``, ``remote`` and ``config --get``. None reaches the network.
        - **The address may hold a password or a token.** It is reduced to ``<host>/<path>`` as soon as it is read,
          and the raw address is never logged, kept or put in an exception.
    """

    PREFERRED: ClassVar[str] = "origin"
    SCP_ADDRESS: ClassVar[str] = r"^(?:[^@/:\s]+@)?(?P<host>[^@/:\s]+):(?P<path>.+)$"

    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The root of the project.
            process (Optional[GitProcess]): The Git process, a default one when ``None``.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.root = Path(root)
        self.process = process if process else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _trim(self, path: str) -> str:
        """Drop the query, the fragment, the slashes around a path and its ``.git`` suffix.

        Args:
            path (str): The path of an address.

        Returns:
            str: The trimmed path, possibly empty.
        """
        self.logger.debug("Trimming the path of an address.")
        text = path.split("?", 1)[0].split("#", 1)[0].strip("/")
        if text.endswith(".git"):
            text = text[: -len(".git")]
        return text.strip("/")

    def _split(self, url: str) -> Optional[List[str]]:
        """Split an address into its host name and its path, dropping the user, password and port.

        Args:
            url (str): The raw address, never logged.

        Returns:
            Optional[List[str]]: The host and the path, or ``None`` for a local or ``file://`` address.
        """
        text = url.strip()
        if "\\" in text:
            return None
        if "://" in text:
            try:
                parts = urlsplit(text)
                host = parts.hostname
            except ValueError:
                self.logger.debug("An address could not be split.")
                return None
            if parts.scheme.lower() == "file" or not host:
                return None
            return [host, parts.path]
        found = re.match(self.SCP_ADDRESS, text)
        if not found:
            return None
        return [found.group("host").lower(), found.group("path")]

    def _address(self, url: str) -> Optional[str]:
        """Reduce an address to ``<host>/<path>``.

        Args:
            url (str): The raw address, never logged.

        Returns:
            Optional[str]: The reduced address, or ``None`` for a local remote or one with no path.
        """
        parts = self._split(url)
        if parts is None:
            return None
        path = self._trim(parts[1])
        if not parts[0] or not path:
            self.logger.debug("An address holds no host or no path.")
            return None
        return f"{parts[0]}/{path}"

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read(self) -> HostFinding:
        """Read the remote of the project.

        Returns:
            HostFinding: The remote's name and its address, with no adapter. Empty when the folder is no repository
                or has no remote.

        Raises:
            SEGitError: If Git is missing, or fails while the root holds a ``.git``.
        """
        code, _ = await self.process.probe(["rev-parse", "--git-dir"], self.root)
        if code != 0:
            if (self.root / ".git").exists():
                self.logger.error("Git cannot read the repository of the project, exit code %d.", code)
                raise SEGitError("Git cannot read the repository of the project.", GitProcess.ACTION)
            self.logger.debug("The project is no Git repository.")
            return HostFinding()
        names = sorted((await self.process.call(["remote"], self.root)).split())
        if not names:
            self.logger.debug("The repository has no remote.")
            return HostFinding()
        name = self.PREFERRED if self.PREFERRED in names else names[0]
        url = await self.process.call(["config", "--get", f"remote.{name}.url"], self.root)
        address = self._address(url)
        self.logger.info("Read the remote %s, with an address: %s.", name, address is not None)
        return HostFinding(remote=name, address=address)
