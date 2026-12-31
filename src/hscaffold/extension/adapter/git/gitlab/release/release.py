from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence
from urllib.parse import quote

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.gitlab.registry.exception import SEInvalidGitLabPackageRegistryException
from hscaffold.model.extension.adapter.git.gitlab.registry.registry import GitLabPackageRegistry


class GitLabRelease:
    """The releases of a GitLab project, with their files as release links (I-T03-01, REQ-T02-07, BR-F6-11).

    Attributes:
        UPLOAD_CONTENT_TYPE (ClassVar[str]): The content type of an uploaded file.
        api (GitLabApi): The HTTP client of the GitLab REST API.
        registry (Optional[GitLabPackageRegistry]): The package registry that holds the files, read from ``app.yaml`` on
            first use.
        logger (Logger): Logger of the class.

    Notes:
        - A release is created once, and a linked file is never sent again, so every call can run again.
    """

    UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"

    def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None:
        """Create the release code.

        Args:
            api (GitLabApi): The HTTP client of the GitLab REST API.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api = api
        self.registry: Optional[GitLabPackageRegistry] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _release_path(self, operation: str, tag: str, path: str = "") -> str:
        """Build the path of one release, and of a resource below it.

        Args:
            operation (str): The operation that asks.
            tag (str): The tag of the release.
            path (str): The path below the release, empty for the release itself.

        Returns:
            str: The path below the address of the API.
        """
        self.logger.debug("Building the path of the release %s.", tag)
        return self.api.project_path(operation, f"/releases/{quote(tag, safe='')}{path}")

    def _package_registry(self) -> GitLabPackageRegistry:
        """Give the package registry, reading ``app.yaml`` the first time.

        Returns:
            GitLabPackageRegistry: The registry of the files of a release.

        Raises:
            SEGitHostRefusedError: If the section is missing or invalid, or ``app.yaml`` cannot be read.
        """
        if self.registry is not None:
            return self.registry
        config = AppConfigFile()
        try:
            self.registry = GitLabPackageRegistry.model_validate(config.section(GitLabPackageRegistry.SECTION))
        except (
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
            SEInvalidGitLabPackageRegistryException,
            ValidationError,
        ) as error:
            self.logger.error("Cannot load %s: %s.", config.path, type(error).__name__)
            raise SEGitHostRefusedError(
                self.api.ADAPTER_ID,
                "create_release",
                f"Cannot read the section {GitLabPackageRegistry.SECTION} of {config.path}.",
                "Reinstall the engine, as the section is part of it.",
            ) from error
        self.logger.debug("Loaded the package registry from %s.", config.path)
        return self.registry

    async def _upload_and_link(self, tag: str, asset: Path) -> None:
        """Upload one file to the package registry, and link it to the release.

        Args:
            tag (str): The tag of the release.
            asset (Path): The file.
        """
        operation = "create_release"
        version = quote(tag.removeprefix("v"), safe="")
        registry = self._package_registry()
        folder = f"/packages/{quote(registry.kind, safe='')}/{quote(registry.package, safe='')}/{version}"
        url = self.api.api_address + self.api.project_path(operation, f"{folder}/{quote(asset.name, safe='')}")
        await self.api.upload(operation, "PUT", url, self.UPLOAD_CONTENT_TYPE, asset.read_bytes())
        await self.api.post(
            operation,
            self._release_path(operation, tag, "/assets/links"),
            {"name": asset.name, "url": url, "link_type": "package"},
        )
        self.logger.info("Attached the file %s to the release %s.", asset.name, tag)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def create(self, tag: str, notes: str) -> None:
        """Create the release of a tag, unless it exists.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Notes:
            - An existing release is kept unchanged.
        """
        operation = "create_release"
        try:
            await self.api.get(operation, self._release_path(operation, tag))
        except SEGitHostNotFoundError:
            await self.api.post(
                operation,
                self.api.project_path(operation, "/releases"),
                {"tag_name": tag, "description": notes},
            )
            self.logger.info("Created the release %s.", tag)
            return
        self.logger.debug("The release %s exists already.", tag)

    async def names(self, tag: str) -> List[str]:
        """List the names of the asset links of a release.

        Args:
            tag (str): The tag of the release.

        Returns:
            List[str]: The names, sorted, none when the release does not exist.
        """
        operation = "release_assets"
        try:
            links = await self.api.get_all(operation, self._release_path(operation, tag, "/assets/links"))
        except SEGitHostNotFoundError:
            self.logger.debug("GitLab has no release %s.", tag)
            return []
        found = sorted(str(link["name"]) for link in links if isinstance(link, dict) and "name" in link)
        self.logger.debug("The release %s has %d links.", tag, len(found))
        return found

    async def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]:
        """Upload each file that has no link yet, and link it to the release.

        Args:
            tag (str): The tag of the release.
            assets (Sequence[Path]): The files.

        Returns:
            Optional[Degradation]: ``None`` when every file is linked, or the degradation that names the refused ones.

        Raises:
            SEGitHostRefusedError: If a file is to be sent and the package registry of ``app.yaml`` cannot be read.

        Notes:
            - A refused file does not stop the others.
        """
        linked = set(await self.names(tag))
        refused: List[str] = []
        for asset in assets:
            if asset.name in linked:
                self.logger.debug("The release %s already has the file %s.", tag, asset.name)
                continue
            self._package_registry()
            try:
                await self._upload_and_link(tag, asset)
            except SEGitHostRefusedError:
                self.logger.warning("GitLab refused the file %s of the release %s.", asset.name, tag)
                refused.append(asset.name)
        if not refused:
            self.logger.debug("Every file is linked to the release %s.", tag)
            return None
        named = ", ".join(refused)
        return Degradation(
            operation="create_release",
            reason=f"GitLab refused the file {named} of the release {tag}.",
            instead=f"Attach {named} to the release {tag} by hand.",
        )

    async def secret_exists(self, name: str) -> bool:
        """Say whether the project holds a CI/CD variable of a name.

        Args:
            name (str): The name of the variable.

        Returns:
            bool: Whether GitLab has the variable.
        """
        operation = "secret_exists"
        try:
            await self.api.get(operation, self.api.project_path(operation, f"/variables/{quote(name, safe='')}"))
        except SEGitHostNotFoundError:
            self.logger.debug("GitLab has no variable %s.", name)
            return False
        self.logger.debug("GitLab has the variable %s.", name)
        return True
