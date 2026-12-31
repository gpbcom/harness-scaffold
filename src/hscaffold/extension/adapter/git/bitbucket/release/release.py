from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence
from uuid import uuid4

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError


class BitbucketDownloads:
    """The Downloads and the pipeline variables of one Bitbucket repository (I-T03-01, REQ-T02-07, BR-F6-11).

    Attributes:
        FIELD (ClassVar[str]): The name of the multipart field that carries a file.
        api (BitbucketApi): The HTTP client of the Bitbucket Cloud REST API.
        logger (Logger): Logger of the class.

    Notes:
        - Bitbucket has no releases, so the files of every release share the Downloads of the repository.
    """

    FIELD: ClassVar[str] = "files"

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create the helper, which makes no call.

        Args:
            api (BitbucketApi): The HTTP client.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _listed(self, operation: str, suffix: str, key: str) -> List[str]:
        """Read one value of each entry of a list of the repository.

        Args:
            operation (str): The operation the errors name.
            suffix (str): The path of the list below the repository.
            key (str): The member of an entry to read.

        Returns:
            List[str]: The values, in the order of the pages.
        """
        entries = await self.api.pages(operation, self.api.repository_path(operation, suffix))
        found = [entry.get(key) for entry in entries if isinstance(entry, dict)]
        self.logger.debug("Read %d entries for %s.", len(found), operation)
        return [value for value in found if isinstance(value, str)]

    async def _upload(self, url: str, asset: Path) -> None:
        """Upload one file as the one part of a multipart body.

        Args:
            url (str): The address of the Downloads of the repository.
            asset (Path): The file.

        Notes:
            - A quote or a line break of the file name is percent-encoded, so that it cannot end the header.
        """
        content = asset.read_bytes()
        boundary = uuid4().hex
        while boundary.encode("ascii") in content:
            boundary = uuid4().hex
        filename = asset.name.replace('"', "%22").replace("\r", "%0D").replace("\n", "%0A")
        head = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{self.FIELD}"; filename="{filename}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n"
        )
        body = head.encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("ascii")
        await self.api.upload("create_release", "POST", url, f"multipart/form-data; boundary={boundary}", body)
        self.logger.info("Uploaded the file %s to the Downloads.", asset.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def names(self) -> List[str]:
        """Name the files in the Downloads of the repository.

        Returns:
            List[str]: The file names, sorted.
        """
        names = sorted(await self._listed("release_assets", "downloads", "name"))
        self.logger.info("Listed %d files of the Downloads.", len(names))
        return names

    async def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]:
        """Upload to the Downloads each file that is not already there.

        Args:
            tag (str): The tag of the release.
            assets (Sequence[Path]): The files of the release.

        Returns:
            Optional[Degradation]: ``None`` when every file is there, else the degradation naming the refused ones.

        Notes:
            - Bitbucket replaces a file of the same name, so a name already there is never sent again.
        """
        present = set(await self.names())
        url = self.api.api_address + self.api.repository_path("create_release", "downloads")
        refused: List[str] = []
        for asset in assets:
            if asset.name in present:
                self.logger.debug("The file %s is already in the Downloads.", asset.name)
                continue
            try:
                await self._upload(url, asset)
            except SEGitHostRefusedError:
                self.logger.warning("Bitbucket refused the file %s of the release %s.", asset.name, tag)
                refused.append(asset.name)
            else:
                present.add(asset.name)
        if not refused:
            self.logger.info("Every file of the release %s is in the Downloads.", tag)
            return None
        names = ", ".join(refused)
        self.logger.warning("%d files of the release %s are left to a person.", len(refused), tag)
        return Degradation(
            operation="create_release",
            reason=f"Bitbucket refused the file {names} of the release {tag}.",
            instead=f"Upload {names} to the Downloads of the repository by hand.",
        )

    async def secret_exists(self, name: str) -> bool:
        """Say whether the repository has a pipeline variable of a name.

        Args:
            name (str): The exact key of the variable.

        Returns:
            bool: Whether a variable has that key. Its value is never read.
        """
        found = name in await self._listed("secret_exists", "pipelines_config/variables", "key")
        self.logger.info("Looked for the pipeline variable %s: found %s.", name, found)
        return found
