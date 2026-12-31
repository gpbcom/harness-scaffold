from __future__ import annotations

# Standard library imports
from importlib.metadata import Distribution, EntryPoint, distributions
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.registry.exception import (
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryImportError,
    SERegistryUnknownNameError,
)
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview


class Registry:
    """Facade over the packs and adapters installed for each kind, third-party ones included.

    Attributes:
        VERSION_ATTRIBUTE (ClassVar[str]): The class attribute that holds the interface version a pack speaks.
        contracts (Dict[RegistryKind, RegistryContract]): The contract of each kind.
        paths (Optional[List[str]]): The folders searched for distributions, ``None`` for ``sys.path``.
        packs (PackSource): Fetches, installs and pins the packs of a Git repository.
        entries (Optional[Dict[RegistryKind, List[RegistryEntry]]]): The entries read, ``None`` until the first need.
        logger (Logger): Logger instance.

    Notes:
        - **A target is imported only by ``get``, ``describe`` and ``check``**, never by ``names``
          or ``scan``.
        - **A class that fails its contract is refused whole, never half loaded.**
        - The registry runs nothing, so it is no runnable.
        - A package that fails to load never affects another name.
    """

    VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"

    def __init__(
        self,
        contracts: Optional[List[RegistryContract]] = None,
        paths: Optional[List[str]] = None,
        packs: Optional[PackSource] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the registry, reading nothing.

        Args:
            contracts (Optional[List[RegistryContract]]): Contracts by kind. A kind with none gets the default one.
            paths (Optional[List[str]]): Folders to search for installed packages. ``None`` means ``sys.path``.
            packs (Optional[PackSource]): Pack source. ``None`` means one on the working folder, which reads nothing.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.contracts: Dict[RegistryKind, RegistryContract] = {
            kind: RegistryContract(kind=kind) for kind in RegistryKind
        }
        for contract in contracts or []:
            self.contracts[contract.kind] = contract
        self.paths = paths
        self.packs = packs if packs else PackSource(Path.cwd())
        self.entries: Optional[Dict[RegistryKind, List[RegistryEntry]]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _distributions(self) -> Iterable[Distribution]:
        """Return the installed distributions of the searched folders.

        Returns:
            Iterable[Distribution]: The distributions found.
        """
        self.logger.debug("Searching %s.", "sys.path" if self.paths is None else self.paths)
        if self.paths is None:
            return distributions()
        return distributions(path=self.paths)

    def _read(self) -> Dict[RegistryKind, List[RegistryEntry]]:
        """Return the entries of every kind, reading them on the first call.

        Returns:
            Dict[RegistryKind, List[RegistryEntry]]: The entries by kind.
        """
        if self.entries is None:
            self.entries = {kind: self.scan(kind) for kind in RegistryKind}
            self.logger.debug("Read the entry points of %d kinds.", len(self.entries))
        return self.entries

    def _entry(self, kind: RegistryKind, name: str) -> RegistryEntry:
        """Find the entry of a name.

        Args:
            kind (RegistryKind): The kind.
            name (str): The name.

        Returns:
            RegistryEntry: The scanned entry.

        Raises:
            SERegistryUnknownNameError: When no package installed the name for the kind.
        """
        entries = self._read()[kind]
        for entry in entries:
            if entry.name == name:
                return entry
        installed = ", ".join(repr(entry.name) for entry in entries)
        known = f"Installed names: {installed}." if entries else "None is installed."
        self.logger.error("Unknown %s name %s.", kind.value, name)
        raise SERegistryUnknownNameError(
            f"No {kind.value} is named {name!r}. "  # noqa: E501
            f"{known}",
            f"Use one of the installed {kind.value} names, or install the package that provides {name!r}.",
        )

    def _load(self, entry: RegistryEntry) -> type:
        """Import the target of an entry and check it is a class.

        Args:
            entry (RegistryEntry): The entry to load.

        Returns:
            type: The loaded class.

        Raises:
            SERegistryImportError: When importing the target fails.
            SERegistryContractError: When the loaded object is not a class.

        Notes:
            - A third-party import may fail with any exception, so it is the one place that catches ``Exception``.
              The failure is reported, never ends the process, and leaves every other package usable.
        """
        point = EntryPoint(name=entry.name, value=entry.target, group=entry.kind.group)
        try:
            loaded = point.load()
        except Exception as error:
            self.logger.error("Import of %s failed: %s.", entry.package, type(error).__name__)
            raise SERegistryImportError(
                f"Importing {entry.target!r} of package {entry.package!r} failed "  # noqa: E501
                f"with {type(error).__name__}: {error}.",
                f"Fix or reinstall package {entry.package!r}.",
            ) from error
        if not isinstance(loaded, type):
            self.logger.error("Target %s of %s is not a class.", entry.target, entry.package)
            raise SERegistryContractError(
                f"The target {entry.target!r} of package {entry.package!r} is not a class.",
                f"Install a version of package {entry.package!r} whose entry point names a class.",
            )
        return loaded

    def _verified(self, kind: RegistryKind, name: str) -> Tuple[RegistryEntry, type, str]:
        """Find, load and verify one entry.

        Args:
            kind (RegistryKind): The kind.
            name (str): The name.

        Returns:
            Tuple[RegistryEntry, type, str]: The entry, its class and the interface version it speaks.
        """
        entry = self._entry(kind, name)
        implementation = self._load(entry)
        version = self.verify(entry, implementation)
        self.logger.debug("Verified %s %s.", kind.value, name)
        return entry, implementation, version

    def _version(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str:
        """Read the interface version of the implementation and check the engine speaks it.

        Args:
            entry (RegistryEntry): The entry the class was loaded from.
            implementation (type): The loaded class.
            contract (RegistryContract): The contract of the entry's kind.

        Returns:
            str: The interface version of the implementation.

        Raises:
            SERegistryContractError: When the version is absent, not a str or not spoken by the engine.
        """
        speaks = ", ".join(contract.interface_versions)
        version = getattr(implementation, self.VERSION_ATTRIBUTE, None)
        if not isinstance(version, str):
            self.logger.error("No %s str on %s of %s.", self.VERSION_ATTRIBUTE, entry.name, entry.package)
            raise SERegistryContractError(
                f"The {entry.kind.value} {entry.name!r} of package {entry.package!r} "  # noqa: E501
                f"declares no {self.VERSION_ATTRIBUTE} str. "
                f"The engine speaks interface versions {speaks}.",
                f"Install a version of package {entry.package!r} that speaks one of the versions {speaks}.",
            )
        if version not in contract.interface_versions:
            self.logger.error("Unsupported version %s on %s of %s.", version, entry.name, entry.package)
            raise SERegistryContractError(
                f"The {entry.kind.value} {entry.name!r} of package {entry.package!r} "  # noqa: E501
                f"needs interface version {version!r}. "
                f"The engine speaks interface versions {speaks}.",
                f"Install a version of package {entry.package!r} that speaks one of the versions {speaks}.",
            )
        return version

    def _operations(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> None:
        """Check that every operation of the contract is a callable attribute of the class.

        Args:
            entry (RegistryEntry): The entry the class was loaded from.
            implementation (type): The loaded class.
            contract (RegistryContract): The contract of the entry's kind.

        Raises:
            SERegistryContractError: When an operation is missing or not callable.
        """
        for operation in contract.operations:
            if not callable(getattr(implementation, operation, None)):
                self.logger.error("Operation %s missing on %s of %s.", operation, entry.name, entry.package)
                raise SERegistryContractError(
                    f"Operation {operation!r} is missing or not callable on the {entry.kind.value} "  # noqa: E501
                    f"{entry.name!r} of package {entry.package!r}.",
                    f"Install a version of package {entry.package!r} that defines the operation {operation!r}.",
                )

    ############################
    # Publicly Exposed Methods #
    ############################

    def kinds(self) -> List[RegistryKind]:
        """List the kinds of pack and adapter.

        Returns:
            List[RegistryKind]: Every kind.
        """
        return list(RegistryKind)

    def scan(self, kind: RegistryKind) -> List[RegistryEntry]:
        """Read the entry points of the group of one kind.

        Args:
            kind (RegistryKind): The kind to read.

        Returns:
            List[RegistryEntry]: One entry per entry point, sorted by name.

        Raises:
            SERegistryDuplicateNameError: When two different packages declare the same name for the kind.
        """
        found: Dict[str, RegistryEntry] = {}
        for distribution in self._distributions():
            package = str(distribution.metadata["Name"])
            for entry_point in distribution.entry_points:
                if entry_point.group != kind.group:
                    continue
                entry = RegistryEntry(
                    kind=kind,
                    name=entry_point.name,
                    target=entry_point.value,
                    package=package,
                    package_version=distribution.version,
                )
                self.logger.debug("Found %s %s of %s.", kind.value, entry.name, package)
                known = found.get(entry.name)
                if known is not None and known.package != package:
                    self.logger.error("Duplicated %s name %s.", kind.value, entry.name)
                    raise SERegistryDuplicateNameError(
                        f"The {kind.value} name {entry.name!r} is declared by {known.package!r} and {package!r}.",
                        "Uninstall one of the two packages.",
                    )
                if known is None:
                    found[entry.name] = entry
        entries = [found[name] for name in sorted(found)]
        self.logger.info("Found %d %s entries.", len(entries), kind.value)
        return entries

    def names(self, kind: RegistryKind) -> List[str]:
        """List the installed names of a kind, importing nothing.

        Args:
            kind (RegistryKind): The kind.

        Returns:
            List[str]: The names, sorted.
        """
        names = [entry.name for entry in self._read()[kind]]
        self.logger.debug("Listed %d %s names.", len(names), kind.value)
        return names

    def get(self, kind: RegistryKind, name: str) -> type:
        """Load the class of a name.

        Args:
            kind (RegistryKind): The kind.
            name (str): The name.

        Returns:
            type: The verified class.
        """
        _, implementation, _ = self._verified(kind, name)
        self.logger.info("Loaded %s %s.", kind.value, name)
        return implementation

    def verify(self, entry: RegistryEntry, implementation: type) -> str:
        """Check a loaded class against the contract of its kind.

        Args:
            entry (RegistryEntry): The entry the class was loaded from.
            implementation (type): The loaded class.

        Returns:
            str: The interface version of the implementation.

        Raises:
            SERegistryContractError: When the version or an operation does not match the contract.
        """
        contract = self.contracts[entry.kind]
        version = self._version(entry, implementation, contract)
        self._operations(entry, implementation, contract)
        self.logger.debug("Verified %s of %s at interface version %s.", entry.name, entry.package, version)
        return version

    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry:
        """Describe a name, with the interface version its class speaks.

        Args:
            kind (RegistryKind): The kind.
            name (str): The name.

        Returns:
            RegistryEntry: The entry with its ``interface_version`` set.
        """
        entry, _, version = self._verified(kind, name)
        self.logger.debug("Described %s %s.", kind.value, name)
        return entry.model_copy(update={"interface_version": version})

    def check(self, kind: RegistryKind, name: str) -> str:
        """Check a name against the contract of its kind.

        Args:
            kind (RegistryKind): The kind.
            name (str): The name.

        Returns:
            str: The interface version the class speaks.
        """
        _, _, version = self._verified(kind, name)
        self.logger.info("Checked %s %s at interface version %s.", kind.value, name, version)
        return version

    def reload(self) -> None:
        """Read the entry points of every kind again.

        Raises:
            SERegistryDuplicateNameError: When two packages declare the same name for a kind.
        """
        self.entries = None
        self._read()
        self.logger.info("Reloaded the entry points.")

    def pins(self) -> List[PackPin]:
        """List the packs pinned in the lock.

        Returns:
            List[PackPin]: The pins, sorted by kind then name.
        """
        pins = self.packs.pinned()
        self.logger.debug("Listed %d pins.", len(pins))
        return pins

    async def fetch(
        self,
        kind: PackKind,
        source: str,
        version: Optional[str] = None,
        indexes: Optional[Sequence[PackIndexConfig]] = None,
    ) -> PackPreview:
        """Fetch a pack from a Git source into a temporary folder, installing nothing.

        Args:
            kind (PackKind): The kind of pack.
            source (str): The Git source, or the name of a pack of an index.
            version (Optional[str]): The tag. ``None`` means the newest one that fits the engine.
            indexes (Optional[Sequence[PackIndexConfig]]): The indexes of ``packs.index``, which resolve a name.

        Returns:
            PackPreview: What installing the pack would pin and write.
        """
        preview = await self.packs.preview(kind, source, version, indexes)
        self.logger.info("Fetched a %s pack.", kind.value)
        return preview
