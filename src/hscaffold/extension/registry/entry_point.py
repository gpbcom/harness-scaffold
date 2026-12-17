from __future__ import annotations

# Standard library imports
from importlib.metadata import Distribution, distributions
from logging import Logger, getLogger
from typing import Dict, Iterable, List, Optional

# First-party imports
from hscaffold.extension.registry.exception import SERegistryDuplicateNameError
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind


class EntryPointScanner:
    """Read the entry points of one kind from the installed distributions, without importing any of them.

    Attributes:
        paths (Optional[List[str]]): The folders searched for distributions, ``None`` for ``sys.path``.
        logger (Logger): Logger instance.

    Notes:
        - **``EntryPoint.load`` is never called**: a target is imported only when it is asked for.
    """

    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            paths (Optional[List[str]]): Folders to search. ``None`` means ``sys.path``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.paths = paths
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

    ############################
    # Publicly Exposed Methods #
    ############################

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
