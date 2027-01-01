from __future__ import annotations

# Standard library imports
import re
import tempfile
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.registry.source.exception import (
    SEPackSourceBaseError,
    SEPackSourceCredentialError,
    SEPackSourceEngineRangeError,
    SEPackSourceLockError,
    SEPackSourceManifestError,
    SEPackSourceUnsignedError,
    SEPackSourceWriteError,
)
from hscaffold.extension.registry.source.index.index import PackIndexFile
from hscaffold.extension.registry.source.layout.layout import PackLayout
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.extension.registry.source.repository.repository import PackRepository
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.index.match.match import PackIndexMatch
from hscaffold.model.extension.registry.source.manifest.manifest import PackManifest
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackSource:
    """Install data packs from a Git repository, versioned, signed and pinned (REQ-T01-07).

    Attributes:
        TEMP_FOLDER (ClassVar[str]): The folder of the project root that holds the temporary checkouts.
        TEMP_PREFIX (ClassVar[str]): The prefix of a temporary checkout's name.
        NAME_PATTERN (ClassVar[str]): What a pack named without a URL looks like.
        root (Path): The project root.
        engine_version (Optional[str]): The engine's version, read on first need when ``None``.
        repository (PackRepository): Lists the tags of a source, clones one and checks its signature.
        index (PackIndexFile): Resolves a pack name through the pack indexes.
        manifests (PackManifestFile): Loads the manifest of a checkout, and checks that a pack is neutral.
        layout (PackLayout): Checks that a pack of skills, hooks or MCP servers holds only data.
        store (PackStore): The pack store of the project, which lists and hashes the files of a pack.
        lock (PackLockFile): The lock file of the project.
        tree (FileTree): What removes a checkout, the read-only files of Git included.
        logger (Logger): Logger of the class.

    Notes:
        - It runs no code of a pack, and Git only through ``PackRepository``.
        - **It never logs a source, an index URL or a credential.**
        - It is no runnable: the work of ``preview`` is one awaited call of the registry.
    """

    TEMP_FOLDER: ClassVar[str] = ".hscaffold"
    TEMP_PREFIX: ClassVar[str] = "pack-"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    def __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the source, reading nothing.

        Args:
            root (Path): The project root.
            engine_version (Optional[str]): The engine's version. ``None`` means the installed version.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.root = root
        self.engine_version = engine_version
        self.repository = PackRepository()
        self.index = PackIndexFile(root, self.repository)
        self.manifests = PackManifestFile()
        self.layout = PackLayout()
        self.store = PackStore(root)
        self.lock = PackLockFile()
        self.tree = FileTree()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _engine(self) -> str:
        """Return the engine's version, reading it on the first call.

        Returns:
            str: The version.
        """
        if self.engine_version is None:
            self.engine_version = PackageVersion().read()
            self.logger.debug("Read the engine version %s.", self.engine_version)
        return self.engine_version

    def _refuse_credential(self, source: str) -> None:
        """Refuse a source that holds a credential, without quoting it.

        Args:
            source (str): The Git source.

        Raises:
            SEPackSourceCredentialError: When the source has a password, or a user name on an ``http`` or ``https`` URL.
        """
        try:
            parts = urlsplit(source)
            username, password, scheme = parts.username, parts.password, parts.scheme.lower()
        except ValueError:
            self.logger.debug("The source is not a URL, so it holds no credential in the URL sense.")
            return
        if password or (username and scheme in ("http", "https")):
            self.logger.error("The source holds a credential.")
            raise SEPackSourceCredentialError(
                "The source holds a credential.",
                "Remove it from the URL and let Git use your own credentials, then try again.",
            )

    def _remove(self, folder: Path) -> None:
        """Remove a temporary folder, whatever it holds.

        Args:
            folder (Path): The folder.
        """
        if self.tree.discard(folder):
            self.logger.debug("Removed the temporary folder %s.", folder.name)

    def _make_folder(self) -> Path:
        """Create the temporary folder of a checkout.

        Returns:
            Path: The new folder, ``<root>/.hscaffold/pack-*``.

        Raises:
            SEPackSourceWriteError: When the folder cannot be created.
        """
        parent = self.root / self.TEMP_FOLDER
        try:
            parent.mkdir(parents=True, exist_ok=True)
            return Path(tempfile.mkdtemp(prefix=self.TEMP_PREFIX, dir=parent))
        except OSError as error:
            self.logger.error("Cannot create a folder in %s: %s.", parent, type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot write {parent} for the checkout.",
                "Check that you may write to the project, then try again.",
            ) from error

    def _fits(self, manifest: PackManifest) -> bool:
        """Check that the engine is in the range of a manifest.

        Args:
            manifest (PackManifest): The manifest.

        Returns:
            bool: ``True`` when the range contains the engine.
        """
        return EngineRange(text=manifest.engine).contains(self._engine())

    def _commit(self, pin: PackPin) -> None:
        """Check the stored copy and write the lock, once the store holds the new folder.

        Args:
            pin (PackPin): The pin to write.

        Raises:
            SEPackSourceWriteError: When the stored copy does not hash to the pin's hash.
        """
        folder = self.store.folder(pin.kind, pin.name)
        if self.store.hash_of(folder) != pin.hash:
            self.logger.error("The stored copy of %s does not match its hash.", pin.name)
            raise SEPackSourceWriteError(
                f"The stored copy in {folder} does not match the hash of the pin.",
                "Fetch the pack again, then install it.",
            )
        self.lock.write(self.root, self.lock.read(self.root).with_pin(pin))
        self.logger.debug("Wrote the lock with %s.", pin.name)

    def _pinned_now(self, kind: PackKind, name: str) -> Optional[PackPin]:
        """Find the pin of a pack that the lock holds now.

        Args:
            kind (PackKind): The kind.
            name (str): The name.

        Returns:
            Optional[PackPin]: The pin in force, or ``None``.
        """
        return self.lock.read(self.root).find(kind, name)

    def _base_of(self, kind: PackKind, manifest: PackManifest) -> Optional[str]:
        """Give the base that the pin of an extension records, from the pin of its base in the lock.

        Args:
            kind (PackKind): The kind of the pack.
            manifest (PackManifest): The manifest of the checkout.

        Returns:
            Optional[str]: ``<name>@<pinned version>``, or ``None`` when the pack extends nothing.

        Raises:
            SEPackSourceBaseError: When the base is not pinned, or is pinned outside the range of the manifest.

        Notes:
            - The base is a pack of the same kind.
            - A leading ``v`` of the pinned tag is left out of the range check, and kept in the text.
        """
        base = manifest.base()
        if base is None:
            self.logger.debug("The pack %s extends nothing.", manifest.name)
            return None
        pinned = self._pinned_now(kind, base.name)
        if pinned is None:
            self.logger.error("The base %s of %s is not pinned.", base.name, manifest.name)
            raise SEPackSourceBaseError(
                f"The pack {manifest.name} extends the {kind.value} pack {base.name}, which is not pinned.",
                f"Install {base.name} in a version of {base.range}, then try again.",
            )
        if not base.contains(pinned.version.removeprefix("v")):
            self.logger.error("The pinned base %s of %s is outside the range.", base.name, manifest.name)
            raise SEPackSourceBaseError(
                f"The pack {manifest.name} needs {base.name} in {base.range}, "  # noqa: E501
                f"but {pinned.version} is pinned.",
                f"Install {base.name} in a version of {base.range}, then try again.",
            )
        self.logger.debug("The base of %s is %s at %s.", manifest.name, base.name, pinned.version)
        return f"{base.name}{base.SEPARATOR}{pinned.version}"

    def _describe(
        self,
        kind: PackKind,
        source: str,
        tag: str,
        manifest: PackManifest,
        signature: str,
        folder: Path,
        index: Optional[str],
    ) -> PackPreview:
        """Describe a checked pack against the pin in force.

        Args:
            kind (PackKind): The kind of the pack.
            source (str): The Git source.
            tag (str): The tag cloned.
            manifest (PackManifest): The manifest of the checkout.
            signature (str): The signature of the tag.
            folder (Path): The checkout.
            index (Optional[str]): The index the name was resolved through, ``None`` for a source.

        Returns:
            PackPreview: The preview.

        Raises:
            SEPackSourceBaseError: When the pack extends a base that is not pinned in its range.

        Notes:
            - A source that equals the one of the pin in force keeps the index of that pin.
        """
        current = self._pinned_now(kind, manifest.name)
        if index is None and current is not None and current.source == source:
            self.logger.debug("The pin in force has the same source, so its index is kept.")
            index = current.index
        changed = current is not None and current.licence != manifest.licence
        pin = PackPin(
            kind=kind,
            name=manifest.name,
            source=source,
            version=tag,
            engine=manifest.engine,
            signature=signature,
            hash=self.store.hash_of(folder),
            previous=current.version if current is not None and current.version != tag else None,
            licence=manifest.licence,
            index=index,
            base=self._base_of(kind, manifest),
        )
        self.logger.info("Previewed %s %s at %s.", kind.value, pin.name, tag)
        return PackPreview(
            pin=pin,
            files=self.store.files(folder),
            checkout=folder,
            homepage=manifest.homepage,
            previous_licence=current.licence if current is not None and changed else None,
            licence_changed=changed,
        )

    async def _newest_fit(self, source: str, folder: Path) -> Tuple[str, PackManifest]:
        """Clone the newest tag whose engine range contains the engine.

        Args:
            source (str): The Git source.
            folder (Path): The temporary folder, empty.

        Returns:
            Tuple[str, PackManifest]: The tag and its manifest, cloned in ``folder``.

        Raises:
            SEPackSourceEngineRangeError: When no tag fits.
        """
        versions = await self.repository.versions(source, self.root)
        for version in versions:
            await self.repository.clone(source, version, folder)
            manifest = self.manifests.load(folder)
            if self._fits(manifest):
                return version, manifest
            self.logger.debug("Version %s does not fit the engine.", version)
            self.tree.remove(folder)
        self.logger.error("No version of the pack fits the engine.")
        raise SEPackSourceEngineRangeError(
            f"No tagged version of the pack fits the engine {self._engine()}.",
            "Install a version whose engine range contains the engine, or change the engine.",
        )

    async def _fetch(
        self,
        kind: PackKind,
        source: str,
        version: Optional[str],
        folder: Path,
        match: Optional[PackIndexMatch],
    ) -> PackPreview:
        """Clone, check and describe a pack in a temporary folder.

        Args:
            kind (PackKind): The kind the person asked for.
            source (str): The stripped Git source.
            version (Optional[str]): The tag, or ``None`` for the newest one that fits.
            folder (Path): The temporary folder.
            match (Optional[PackIndexMatch]): The index entry of a pack asked by name, ``None`` for a source.

        Returns:
            PackPreview: The preview.

        Raises:
            SEPackSourceManifestError: When the manifest is of another kind, or names another pack than the one asked.
            SEPackSourceEngineRangeError: When the engine range excludes the engine.
            SEPackSourceBaseError: When the pack extends a base that is not pinned in its range.
            SEPackSourceLayoutError: When a skill, hook or MCP server pack holds more than the data of its layout.
            SEPackSourceNotNeutralError: When a workflow, skill, hook or MCP server pack names a vendor word.
        """
        if version is None:
            tag, manifest = await self._newest_fit(source, folder)
        else:
            tag = version
            await self.repository.clone(source, tag, folder)
            manifest = self.manifests.load(folder)
        if manifest.kind != kind:
            self.logger.error("The manifest is of kind %s, not %s.", manifest.kind.value, kind.value)
            raise SEPackSourceManifestError(
                f"The manifest of {manifest.name} is of kind {manifest.kind.value}, not {kind.value}.",
                "Install the pack with the kind its manifest names.",
            )
        if match is not None and manifest.name != match.entry.name:
            self.logger.error("The manifest names another pack than the index entry.")
            raise SEPackSourceManifestError(
                f"The manifest names {manifest.name}, but the index lists the pack {match.entry.name}.",
                "Report it to the owner of the index, or give the Git URL of the pack.",
            )
        signature = await self.repository.signature_of(source, folder, tag)
        if not self._fits(manifest):
            self.logger.error("The engine range of %s excludes the engine.", manifest.name)
            raise SEPackSourceEngineRangeError(
                f"The pack {manifest.name} needs the engine in {manifest.engine}, "  # noqa: E501
                f"but the engine is {self._engine()}.",
                "Choose a version of the pack that fits the engine, or change the engine.",
            )
        match kind:
            case PackKind.HOOK | PackKind.MCP_SERVER | PackKind.SKILL | PackKind.WORKFLOW:
                names = self.store.files(folder)
                self.layout.check(kind, folder, names)
                self.manifests.ensure_neutral(folder, names)
        return self._describe(kind, source, tag, manifest, signature, folder, match.index if match else None)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_name(self, source: str) -> bool:
        """Tell a pack named without a URL from a source.

        Args:
            source (str): What the person gave.

        Returns:
            bool: ``True`` when it matches ``NAME_PATTERN`` and names nothing in the project root.
        """
        return bool(re.fullmatch(self.NAME_PATTERN, source.strip())) and not (self.root / source.strip()).exists()

    def pinned(self) -> List[PackPin]:
        """List the pinned packs, after checking each against the store.

        Returns:
            List[PackPin]: The pins, sorted by kind then name, or ``[]`` when there is no lock.

        Raises:
            SEPackSourceLockError: When a pinned pack's folder is missing or does not match its hash.
        """
        pins = list(self.lock.read(self.root).packs)
        for pin in pins:
            folder = self.store.folder(pin.kind, pin.name)
            if not self.store.holds(pin.kind, pin.name) or self.store.hash_of(folder) != pin.hash:
                self.logger.error("The store does not match the lock for %s.", pin.name)
                raise SEPackSourceLockError(
                    f"The stored pack {pin.name} does not match the field hash of the lock.",
                    "Install the pack again from its pinned version.",
                )
        self.logger.debug("Listed %d pinned packs.", len(pins))
        return pins

    def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin:
        """Put a previewed pack in the store and pin it.

        Args:
            preview (PackPreview): The preview of the pack.
            trusted_name (Optional[str]): The name of an unsigned pack the person confirmed.

        Returns:
            PackPin: The pin written to the lock.

        Raises:
            SEPackSourceUnsignedError: When the pack is unsigned and its name was not confirmed.
            SEPackSourceWriteError: When the store or the lock cannot be written, naming the file.

        Notes:
            - The store and the lock are left as they were on any failure.
            - ``preview.checkout`` is removed in every case.
        """
        pin = preview.pin
        try:
            if pin.signature == PackPin.UNSIGNED and trusted_name != pin.name:
                self.logger.error("The pack %s is unsigned and was not confirmed.", pin.name)
                raise SEPackSourceUnsignedError(
                    f"The pack {pin.name} is unsigned and its name was not confirmed.",
                    f"Confirm the name {pin.name} to install it unsigned, or choose a signed version.",
                )
            self.store.place(pin.kind, pin.name, preview.checkout, partial(self._commit, pin))
        finally:
            self._remove(preview.checkout)
        self.logger.info("Installed %s %s at %s.", pin.kind.value, pin.name, pin.version)
        return pin

    def discard(self, preview: PackPreview) -> None:
        """Remove the checkout of a declined or dry-run preview.

        Args:
            preview (PackPreview): The preview.
        """
        self._remove(preview.checkout)
        self.logger.info("Discarded the preview of %s.", preview.pin.name)

    def remove(self, kind: PackKind, name: str) -> PackPin:
        """Remove a pinned pack, its pin first and its folder after.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Returns:
            PackPin: The pin removed.

        Raises:
            SEPackSourceLockError: When the pack is not pinned.

        Notes:
            - It touches nothing the lock does not list (BR-F3-02).
        """
        current = self.lock.read(self.root)
        pin = current.find(kind, name)
        if pin is None:
            self.logger.error("The pack %s is not pinned.", name)
            raise SEPackSourceLockError(
                f"The pack {name} of kind {kind.value} is not pinned in the lock.",
                "List the pinned packs, then remove one of them.",
            )
        self.lock.write(self.root, current.without(kind, name))
        self.store.delete(kind, name)
        self.logger.info("Removed %s %s.", kind.value, name)
        return pin

    async def preview(
        self,
        kind: PackKind,
        source: str,
        version: Optional[str] = None,
        indexes: Optional[Sequence[PackIndexConfig]] = None,
    ) -> PackPreview:
        """Fetch a pack into a temporary folder and describe what installing it would do.

        Args:
            kind (PackKind): The kind of pack the person asked for.
            source (str): The Git source, without a credential, or the name of a pack of an index.
            version (Optional[str]): The tag to fetch. ``None`` means the newest one that fits the engine.
            indexes (Optional[Sequence[PackIndexConfig]]): The indexes of ``packs.index``, which resolve a name.

        Returns:
            PackPreview: The pin, the files, the temporary folder, the homepage and the licence change.

        Raises:
            SEPackSourceBaseError: When the pack extends a base that is not pinned in its range.
            SEPackSourceCredentialError: When the source holds a credential.
            SEPackSourceEngineRangeError: When the engine range excludes the engine.
            SEPackSourceManifestError: When the manifest is of another kind, or names another pack than the one asked.
            SEPackSourceIndexMissingError: When a name is given and there is no index.
            SEPackSourceIndexNameError: When no index holds the name.
            SEPackSourceIndexError: When the entry is of another kind, or an index file is invalid.
            SEPackSourceIndexUnsignedError: When an index read does not verify.
            SEPackSourceWithdrawnError: When the entry is withdrawn.
            SEPackSourceLayoutError: When a skill, hook or MCP server pack holds more than the data of its layout.
            SEPackSourceNotNeutralError: When a workflow, skill, hook or MCP server pack names a vendor word.

        Notes:
            - It writes nothing but temporary folders, which it removes before any failure.
            - A name is resolved before the checkout folder is made, so a refused name makes none.
        """
        source = source.strip()
        match: Optional[PackIndexMatch] = None
        if self.is_name(source):
            match = await self.index.resolve(kind, source, indexes or [])
            source = match.entry.source
        self._refuse_credential(source)
        folder = self._make_folder()
        try:
            return await self._fetch(kind, source, version, folder, match)
        except SEException:
            self.logger.error("The preview failed, so its temporary folder goes.")
            self._remove(folder)
            raise
