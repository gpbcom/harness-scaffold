from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Type

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.exception import (
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryImportError,
    SERegistryUnknownNameError,
)
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
)
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind


class CaptureDriver:
    """The capture driver that ``gui.capture.driver`` names, found through the registry.

    Attributes:
        KEY (ClassVar[str]): The key of ``harness.yaml`` that names the driver.
        DEFAULT (ClassVar[str]): The driver used when the key is unset.
        EXTRA (ClassVar[str]): The optional extra that installs the default driver.
        registry (Registry): The registry that finds the installed drivers.
        logger (Logger): Logger instance.
    """

    KEY: ClassVar[str] = "gui.capture.driver"
    DEFAULT: ClassVar[str] = "playwright"
    EXTRA: ClassVar[str] = "harness-scaffold[gui]"

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the driver lookup, reading nothing.

        Args:
            registry (Optional[Registry]): The registry to search. A new one is created when it is ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unknown(self, name: str) -> SECaptureDriverUnknownError:
        """Build the error of a name that no installed package registers.

        Args:
            name (str): The name asked for.

        Returns:
            SECaptureDriverUnknownError: The error, naming the key, the installed drivers and what to install.
        """
        drivers = self.installed()
        listed = ", ".join(repr(driver) for driver in drivers)
        known = f"Installed drivers: {listed}." if drivers else "None is installed."
        self.logger.error("Unknown capture driver %s.", name)
        return SECaptureDriverUnknownError(
            f"{self.KEY} names {name!r}, which no installed package registers. "  # noqa: E501
            f"{known}",
            f"Install {self.install_hint(name)}, or set {self.KEY} to an installed driver.",
        )

    def _unloadable(self, name: str, reason: str) -> SECaptureDriverUnloadableError:
        """Build the error of a registered driver that cannot be used.

        Args:
            name (str): The name asked for.
            reason (str): One or more sentences that say why it cannot be used.

        Returns:
            SECaptureDriverUnloadableError: The error, naming the key and what to install.
        """
        self.logger.error("The capture driver %s cannot be loaded.", name)
        return SECaptureDriverUnloadableError(
            f"The driver {name!r} of {self.KEY} cannot be loaded. "  # noqa: E501
            f"{reason}",
            f"Install or update {self.install_hint(name)}.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def chosen(self, gui: Optional[GuiConfig]) -> str:
        """Choose the driver name of a project.

        Args:
            gui (Optional[GuiConfig]): The ``gui`` section of the project, if it has one.

        Returns:
            str: ``gui.capture.driver`` when the capture settings are written, else ``DEFAULT``.
        """
        name = gui.capture.driver if gui and gui.capture else self.DEFAULT
        self.logger.debug("Chose the capture driver %s.", name)
        return name

    def installed(self) -> List[str]:
        """List the installed drivers, importing nothing.

        Returns:
            List[str]: The names, sorted.
        """
        return self.registry.names(RegistryKind.CAPTURE)

    def install_hint(self, name: str) -> str:
        """Name what to install to get a driver.

        Args:
            name (str): The driver name.

        Returns:
            str: ``EXTRA`` for the default driver, else the package that registers the name.
        """
        return (
            self.EXTRA
            if name == self.DEFAULT
            else f"the package that registers {name!r} under {RegistryKind.CAPTURE.group}"
        )

    def resolve(self, name: str) -> Type[Capture]:
        """Load the class of a driver.

        Args:
            name (str): The driver name.

        Returns:
            Type[Capture]: The class, which speaks the capture interface.

        Raises:
            SECaptureDriverUnknownError: When no installed package registers the name.
            SECaptureDriverUnloadableError: When the driver cannot be imported or is no capture.
        """
        try:
            driver = self.registry.get(RegistryKind.CAPTURE, name)
        except SERegistryUnknownNameError as error:
            self.logger.error("No capture driver is named %s.", name)
            raise self._unknown(name) from error
        except (SERegistryImportError, SERegistryContractError) as error:
            self.logger.error("Loading the capture driver %s failed: %s.", name, type(error).__name__)
            raise self._unloadable(name, error.cause) from error
        if not issubclass(driver, Capture):
            self.logger.error("The class of the capture driver %s is no Capture.", name)
            raise self._unloadable(name, "Its class is not a subclass of Capture.")
        self.logger.debug("Resolved the capture driver %s.", name)
        return driver

    def describe(self, name: str) -> RegistryEntry:
        """Describe a driver, with the interface version it speaks.

        Args:
            name (str): The driver name.

        Returns:
            RegistryEntry: The entry with its ``interface_version`` set.

        Notes:
            - Raises the errors of ``resolve``, which checks the driver first.
        """
        self.resolve(name)
        entry = self.registry.describe(RegistryKind.CAPTURE, name)
        self.logger.debug("Described the capture driver %s.", name)
        return entry

    def problem(self, name: str) -> Optional[str]:
        """Say why a driver cannot be used, without raising.

        Args:
            name (str): The driver name.

        Returns:
            Optional[str]: ``None`` when the driver resolves, else the cause and the action.
        """
        try:
            self.resolve(name)
        except (SECaptureDriverUnknownError, SECaptureDriverUnloadableError, SERegistryDuplicateNameError) as error:
            self.logger.warning("The capture driver %s has a problem: %s.", name, type(error).__name__)
            return f"{error.cause} {error.action}"
        self.logger.debug("The capture driver %s has no problem.", name)
        return None
