from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.packaging.freeze.listing.listing import KindListing


class RegistryListingEntry:
    """Entry script of the frozen build that lists what the registry finds.

    Attributes:
        registry (Registry): Registry whose names are listed.
        logger (Logger): Logger of the entry.

    Notes:
        - cx_Freeze freezes this file as the program ``hscaffold-registry-listing``, so that CI can check that the
          frozen registry finds what the Python package's registry finds.
        - It imports no target: it only reads the entry points of the registry.
        - The folder is named ``packaging``, so it is never imported as a package.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the entry.

        Args:
            registry (Optional[Registry]): Registry to list, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.registry = registry if registry is not None else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def listing(self) -> List[KindListing]:
        """List the names of every kind.

        Returns:
            List[KindListing]: The sorted names of each kind, in the order of the registry's kinds.

        Raises:
            SERegistryDuplicateNameError: When two packages declare one name for one kind.
        """
        listing: List[KindListing] = []
        for kind in self.registry.kinds():
            listing.append(KindListing(kind=kind, names=self.registry.names(kind)))
            self.logger.debug("Listed %d names of kind %s.", len(listing[-1].names), kind.value)
        return listing

    def text(self) -> str:
        """Render the listing as one JSON line.

        Returns:
            str: The listing with sorted keys, ending with one newline.
        """
        return json.dumps({entry.kind.value: entry.names for entry in self.listing()}, sort_keys=True) + "\n"

    @staticmethod
    def main() -> None:
        """Write the listing to the standard output.

        Notes:
            - The logs go to the standard error, so the standard output holds the listing alone.
        """
        LogSetup(mask=SecretMask()).configure()
        entry = RegistryListingEntry()
        sys.stdout.write(entry.text())
        entry.logger.info("Wrote the registry listing.")


if __name__ == "__main__":
    RegistryListingEntry.main()
