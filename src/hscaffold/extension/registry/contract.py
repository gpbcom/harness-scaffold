from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.entry.entry import RegistryEntry


class ContractVerifier:
    """Checker of a loaded pack or adapter class against the contract of its kind.

    Attributes:
        VERSION_ATTRIBUTE (str): Name of the class attribute that holds the interface version an implementation speaks.
        logger (Logger): Logger of the verifier.

    Notes:
        - The method is named ``verify`` because ``Registry.check`` lives in the same layer.
        - **A class that fails is refused whole, never half loaded.**
    """

    VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the verifier.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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

    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str:
        """Check a loaded class against the contract of its kind.

        Args:
            entry (RegistryEntry): The entry the class was loaded from.
            implementation (type): The loaded class.
            contract (RegistryContract): The contract of the entry's kind.

        Returns:
            str: The interface version of the implementation.

        Raises:
            SERegistryContractError: When the version or an operation does not match the contract.
        """
        version = self._version(entry, implementation, contract)
        self._operations(entry, implementation, contract)
        self.logger.debug("Verified %s of %s at interface version %s.", entry.name, entry.package, version)
        return version
