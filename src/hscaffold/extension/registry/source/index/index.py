from __future__ import annotations

# Standard library imports
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.extension.registry.source.exception import (
    SEPackSourceIndexError,
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceSignatureError,
    SEPackSourceWithdrawnError,
    SEPackSourceWriteError,
)
from hscaffold.extension.registry.source.repository.repository import PackRepository
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.index.index import PackIndex
from hscaffold.model.extension.registry.source.index.match.match import PackIndexMatch
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class PackIndexFile:
    """A signed pack index, read from its Git repository at its pinned tag, and the names it resolves (REQ-T01-11).

    Attributes:
        TEMP_FOLDER (ClassVar[str]): The folder of the project that holds temporary checkouts.
        TEMP_PREFIX (ClassVar[str]): The prefix of the temporary checkout of an index.
        root (Path): The root of the project.
        repository (PackRepository): The Git access to the index repositories.
        tree (FileTree): The remover of temporary checkouts.
        logger (Logger): The logger of the class.

    Notes:
        - **A URL, a source and Git's output are never logged.**
        - Nothing is pushed or written to an index repository.
        - **No name is resolved from an index whose tag is unsigned or does not verify.**
    """

    TEMP_FOLDER: ClassVar[str] = ".hscaffold"
    TEMP_PREFIX: ClassVar[str] = "index-"

    def __init__(
        self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The root of the project.
            repository (Optional[PackRepository]): The Git access, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.repository = repository if repository else PackRepository()
        self.tree = FileTree()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _make_folder(self) -> Path:
        """Create the temporary folder of a checkout.

        Returns:
            Path: The new folder, ``<root>/.hscaffold/index-*``.

        Raises:
            SEPackSourceWriteError: When the folder cannot be created.
        """
        parent = self.root / self.TEMP_FOLDER
        try:
            parent.mkdir(parents=True, exist_ok=True)
            folder = Path(tempfile.mkdtemp(prefix=self.TEMP_PREFIX, dir=parent))
        except OSError as error:
            self.logger.error("Cannot create a temporary folder: %s.", type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot write {parent} for the checkout.",
                "Check that you may write to the project, then try again.",
            ) from error
        self.logger.debug("Created the temporary folder %s.", folder.name)
        return folder

    def _unsigned(self, index: PackIndexConfig) -> SEPackSourceIndexUnsignedError:
        """Build the refusal of an index that is not signed or does not verify.

        Args:
            index (PackIndexConfig): The index refused.

        Returns:
            SEPackSourceIndexUnsignedError: The error to raise.
        """
        return SEPackSourceIndexUnsignedError(
            f"The tag {index.tag} of the index {index.url} is unsigned or does not verify.",
            "Trust the signer's key in your Git configuration, or pin a signed tag in packs.index.",
        )

    async def _verify(self, index: PackIndexConfig, folder: Path) -> None:
        """Check that the checkout of an index is the content of a signed tag that verifies.

        Args:
            index (PackIndexConfig): The index.
            folder (Path): Its clone at the pinned tag.

        Raises:
            SEPackSourceIndexUnsignedError: If the tag is unsigned or does not verify, or a branch was cloned.
            SEPackSourceUnreachableError: If Git cannot run.

        Notes:
            - Git clones a branch before a tag of the same name, and no signature covers a branch. The checkout of a
              tag has a detached ``HEAD``.
        """
        try:
            signature = await self.repository.signature_of(index.url, folder, index.tag)
        except SEPackSourceSignatureError as error:
            self.logger.error("Git does not trust the tag of an index.")
            raise self._unsigned(index) from error
        if signature == PackPin.UNSIGNED:
            self.logger.error("The tag of an index is not signed.")
            raise self._unsigned(index)
        if (folder / ".git" / "HEAD").read_text(encoding="utf-8").startswith("ref:"):
            self.logger.error("A branch of an index hides its tag.")
            raise self._unsigned(index)
        self.logger.debug("The tag of the index verifies.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, folder: Path) -> PackIndex:
        """Read and validate the index file of a folder.

        Args:
            folder (Path): The folder that holds the index file.

        Returns:
            PackIndex: The validated index.

        Raises:
            SEPackSourceIndexError: If the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        path = folder / PackIndex.FILE_NAME
        action = f"Fix {PackIndex.FILE_NAME} in the index repository, then pin the new tag in packs.index."
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", PackIndex.FILE_NAME, type(error).__name__)
            raise SEPackSourceIndexError(f"Cannot read {PackIndex.FILE_NAME} of the index.", action) from error
        if not isinstance(data, dict):
            self.logger.error("%s is not a mapping.", PackIndex.FILE_NAME)
            raise SEPackSourceIndexError(f"{PackIndex.FILE_NAME} of the index is not a mapping.", action)
        try:
            index = PackIndex.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Invalid %s: %s.", PackIndex.FILE_NAME, type(error).__name__)
            raise SEPackSourceIndexError(f"Invalid {PackIndex.FILE_NAME} in the index.", action) from error
        self.logger.info("Loaded an index of %d packs.", len(index.packs))
        return index

    async def read(self, index: PackIndexConfig) -> PackIndex:
        """Clone an index at its pinned tag, verify the tag and read its file.

        Args:
            index (PackIndexConfig): The index.

        Returns:
            PackIndex: The validated index.

        Raises:
            SEPackSourceIndexUnsignedError: If the tag is unsigned or does not verify.
            SEPackSourceIndexError: If the index file is missing or invalid.
            SEPackSourceUnreachableError: If Git cannot reach the index.
            SEPackSourceWriteError: If the temporary folder cannot be created.
        """
        folder = self._make_folder()
        try:
            await self.repository.clone(index.url, index.tag, folder)
            await self._verify(index, folder)
            content = self.load(folder)
        finally:
            self.tree.discard(folder)
        self.logger.info("Read an index at its pinned tag.")
        return content

    async def resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch:
        """Resolve a pack name through the indexes, in their order.

        Args:
            kind (PackKind): The kind of pack asked for.
            name (str): The name of the pack.
            indexes (Sequence[PackIndexConfig]): The indexes of ``packs.index``.

        Returns:
            PackIndexMatch: The entry of the first index that holds the name, and that index.

        Raises:
            SEPackSourceIndexMissingError: If there is no index.
            SEPackSourceIndexNameError: If no index holds the name.
            SEPackSourceIndexError: If the entry is of another kind, or an index file is invalid.
            SEPackSourceWithdrawnError: If the entry is withdrawn.
            SEPackSourceIndexUnsignedError: If an index read does not verify.
            SEPackSourceUnreachableError: If Git cannot reach an index.
            SEPackSourceWriteError: If a temporary folder cannot be created.
        """
        if not indexes:
            self.logger.error("A pack is named without a URL and packs.index lists no index.")
            raise SEPackSourceIndexMissingError(
                f"The pack {name} has no URL and packs.index lists no index.",
                "Give the Git URL of the pack instead, or add packs.index.",
            )
        for index in indexes:
            entry = (await self.read(index)).find(name)
            if entry is None:
                self.logger.debug("An index does not hold the name.")
                continue
            if entry.kind != kind:
                self.logger.error("The index holds the name under another kind.")
                raise SEPackSourceIndexError(
                    f"The index {index.reference} holds {name} as a {entry.kind.value} pack, not {kind.value}.",
                    "Ask for the kind the index lists, or give the Git URL of the pack.",
                )
            if entry.is_withdrawn:
                self.logger.error("The pack named is withdrawn.")
                raise SEPackSourceWithdrawnError(
                    f"The pack {name} is withdrawn from the index {index.reference}: {entry.withdrawn}",
                    "Choose another pack.",
                )
            self.logger.info("Resolved a name through an index.")
            return PackIndexMatch(entry=entry, index=index.reference)
        self.logger.error("No index of packs.index holds the name.")
        raise SEPackSourceIndexNameError(
            f"No index of packs.index holds the pack {name}.",
            "Check the name, or give the Git URL of the pack.",
        )

    async def withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]:
        """List the pinned packs whose entry their index has now withdrawn.

        Args:
            pins (Sequence[PackPin]): The pins of the lock.
            indexes (Sequence[PackIndexConfig]): The indexes of ``packs.index``.

        Returns:
            List[PackIndexMatch]: One match for each withdrawn pin, in the order of the pins.

        Raises:
            SEPackSourceIndexUnsignedError: If an index read does not verify.
            SEPackSourceIndexError: If an index file is missing or invalid.
            SEPackSourceUnreachableError: If Git cannot reach an index.
            SEPackSourceWriteError: If a temporary folder cannot be created.

        Notes:
            - A pin records ``<url>@<tag>``, and the index is read at the tag configured now, not at the recorded one.
        """
        recorded = [(pin, pin.index.rsplit("@", 1)[0]) for pin in pins if pin.index]
        urls = {url for _, url in recorded}
        configured = {index.reference: index for index in indexes if index.url in urls}
        contents: Dict[str, PackIndex] = {}
        for reference, index in configured.items():
            contents[reference] = await self.read(index)
        matches: List[PackIndexMatch] = []
        for pin, url in recorded:
            for reference, content in contents.items():
                entry = content.find(pin.name) if configured[reference].url == url else None
                if entry is not None and entry.kind == pin.kind and entry.is_withdrawn:
                    matches.append(PackIndexMatch(entry=entry, index=reference))
                    break
        self.logger.info("Found %d withdrawn packs.", len(matches))
        return matches
