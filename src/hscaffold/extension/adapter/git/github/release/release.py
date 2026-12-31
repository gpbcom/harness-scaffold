from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
)


class GitHubRelease:
    """The releases of a GitHub repository, with their attached files and the names of its CI secrets.

    Attributes:
        UPLOAD_CONTENT_TYPE (ClassVar[str]): The ``Content-Type`` of an uploaded file.
        client (GitHubClient): The REST client.
        repository (str): The ``repos/<owner>/<name>`` path of the repository.
        logger (Logger): Logger of the class.

    Notes:
        - **A release is created once and never replaced, and a file already attached is never uploaded again**
          (BR-F6-11).
    """

    UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"

    def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None:
        """Create the release operations of one repository.

        Args:
            client (GitHubClient): The REST client.
            repository (str): The ``repos/<owner>/<name>`` path of the repository.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.client = client
        self.repository = repository
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, operation: str, cause: str) -> SEGitHostRefusedError:
        """Build the error of an answer that is not the one expected, which the caller logs.

        Args:
            operation (str): The operation that read it.
            cause (str): One sentence that names what is wrong.

        Returns:
            SEGitHostRefusedError: The error to raise.
        """
        self.logger.debug("Building the error of the answer of %s.", operation)
        return SEGitHostRefusedError(self.client.ADAPTER_ID, operation, cause, self.client.NOT_JSON_ACTION)

    async def _read(self, operation: str, tag: str) -> Dict[str, JsonValue]:
        """Read the release of a tag.

        Args:
            operation (str): The operation that reads it.
            tag (str): The tag of the release.

        Returns:
            Dict[str, JsonValue]: The release.

        Raises:
            SEGitHostRefusedError: If the answer is no object.
        """
        self.logger.debug("Reading the release %s for %s.", tag, operation)
        found = await self.client.request(operation, "GET", f"{self.repository}/releases/tags/{quote(tag, safe='')}")
        if not isinstance(found, dict):
            self.logger.error("GitHub operation %s failed: the answer cannot be read.", operation)
            raise self._unreadable(operation, "The GitHub release is not an object.")
        return found

    async def _attached(self, operation: str, release: Dict[str, JsonValue]) -> List[str]:
        """Read the names of every file attached to a release, page by page.

        Args:
            operation (str): The operation that reads them.
            release (Dict[str, JsonValue]): The release.

        Returns:
            List[str]: The names, in the order of the host.

        Raises:
            SEGitHostRefusedError: If the release has no id, or a file has no name.
        """
        identifier = release.get("id")
        if not isinstance(identifier, int):
            self.logger.error("GitHub operation %s failed: the answer cannot be read.", operation)
            raise self._unreadable(operation, "The GitHub release has no id.")
        names: List[str] = []
        for asset in await self.client.pages(operation, f"{self.repository}/releases/{identifier}/assets"):
            name = asset.get("name") if isinstance(asset, dict) else None
            if not isinstance(name, str):
                self.logger.error("GitHub operation %s failed: the answer cannot be read.", operation)
                raise self._unreadable(operation, "A file of the GitHub release has no name.")
            names.append(name)
        self.logger.debug("The release %d has %d files.", identifier, len(names))
        return names

    ############################
    # Publicly Exposed Methods #
    ############################

    async def create(self, tag: str, notes: str) -> None:
        """Create the release of a tag, unless it exists, which is then kept unchanged.

        Args:
            tag (str): The tag of the release, which also names it.
            notes (str): The release notes.
        """
        operation = "create_release"
        try:
            await self._read(operation, tag)
        except SEGitHostNotFoundError:
            body: JsonValue = {"tag_name": tag, "name": tag, "body": notes}
            await self.client.request(operation, "POST", f"{self.repository}/releases", body=body)
            self.logger.info("Created the release %s.", tag)
            return
        self.logger.info("The release %s exists and is kept unchanged.", tag)

    async def names(self, tag: str) -> List[str]:
        """List the files attached to the release of a tag.

        Args:
            tag (str): The tag of the release.

        Returns:
            List[str]: The names, sorted, none when the release does not exist.
        """
        operation = "release_assets"
        try:
            release = await self._read(operation, tag)
        except SEGitHostNotFoundError:
            self.logger.debug("GitHub has no release %s.", tag)
            return []
        return sorted(await self._attached(operation, release))

    async def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]:
        """Upload to the release of a tag each file it does not hold yet, in the order given.

        Args:
            tag (str): The tag of the release.
            assets (Sequence[Path]): The files to attach.

        Returns:
            Optional[Degradation]: ``None`` when every file is attached, else the files a person attaches.

        Raises:
            SEGitHostRefusedError: If the release has no upload address.

        Notes:
            - A refused file does not stop the next ones from being tried.
        """
        operation = "create_release"
        release = await self._read(operation, tag)
        address = release.get("upload_url")
        if not isinstance(address, str) or not address:
            self.logger.error("GitHub operation %s failed: the answer cannot be read.", operation)
            raise self._unreadable(operation, "The GitHub release has no upload address.")
        upload_url = address.partition("{")[0]
        attached = set(await self._attached(operation, release))
        refused: List[str] = []
        for asset in assets:
            if asset.name in attached:
                self.logger.debug("The file %s is already attached to %s.", asset.name, tag)
                continue
            url = f"{upload_url}?name={quote(asset.name, safe='')}"
            try:
                await self.client.upload(operation, "POST", url, self.UPLOAD_CONTENT_TYPE, asset.read_bytes())
            except SEGitHostError as error:
                self.logger.warning(
                    "GitHub refused the file %s of the release %s: %s.", asset.name, tag, type(error).__name__
                )
                refused.append(asset.name)
                continue
            attached.add(asset.name)
            self.logger.info("Attached the file %s to the release %s.", asset.name, tag)
        if not refused:
            self.logger.debug("Every file is attached to the release %s.", tag)
            return None
        names = ", ".join(refused)
        return Degradation(
            operation=operation,
            reason=f"GitHub refused the file {names} of the release {tag}.",
            instead=f"Attach {names} to the release {tag} by hand.",
        )

    async def secret_exists(self, name: str) -> bool:
        """Say whether the repository's CI holds a secret of a name.

        Args:
            name (str): The exact name of the secret.

        Returns:
            bool: Whether GitHub finds it.
        """
        try:
            await self.client.request(
                "secret_exists", "GET", f"{self.repository}/actions/secrets/{quote(name, safe='')}"
            )
        except SEGitHostNotFoundError:
            self.logger.debug("GitHub has no secret %s.", name)
            return False
        self.logger.debug("GitHub has the secret %s.", name)
        return True
