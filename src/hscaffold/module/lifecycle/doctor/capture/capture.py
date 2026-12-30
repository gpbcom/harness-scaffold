from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Type

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.exception import SERegistryDuplicateNameError
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
)
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.module.lifecycle.doctor.section.section import DoctorSection
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from hscaffold.module.spec.capture.factory.factory import CaptureFactory


class CaptureCheck(DoctorSection):
    """The Capture section of the doctor: the installed capture drivers and what the chosen one cannot capture.

    Attributes:
        gui (GuiConfig): The ``gui`` section of the project.
        driver (CaptureDriver): The lookup of the capture drivers.
        logger (Logger): Logger instance.

    Notes:
        - **A driver is never initialised**, only its ``capabilities()`` are read.
        - **A driver is shown as passed only when it passed its contract.**
    """

    def __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None:
        """Create the check, reading nothing.

        Args:
            gui (GuiConfig): The ``gui`` section of the project.
            driver (Optional[CaptureDriver]): The driver lookup, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.gui = gui
        self.driver = driver if driver else CaptureDriver()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, status: CheckStatus, subject: str, detail: str, fix: Optional[str] = None) -> DoctorCheck:
        """Build one line of the section.

        Args:
            status (CheckStatus): The status.
            subject (str): What the line is about.
            detail (str): What was found.
            fix (Optional[str]): The fix, if any.

        Returns:
            DoctorCheck: The line.
        """
        return DoctorCheck(section=CheckSection.CAPTURE, status=status, subject=subject, detail=detail, fix=fix)

    def _driver_line(self, name: str) -> DoctorCheck:
        """Check one installed driver against its contract.

        Args:
            name (str): The driver name.

        Returns:
            DoctorCheck: An OK line with the interface version, or a failure with what to install.
        """
        try:
            entry = self.driver.describe(name)
        except (SECaptureDriverUnknownError, SECaptureDriverUnloadableError) as error:
            self.logger.warning("The capture driver %s did not pass: %s.", name, type(error).__name__)
            fix = f"Install {self.driver.install_hint(name)}."
            return self._line(CheckStatus.FAIL, name, f"contract not passed: {error.cause}", fix)
        self.logger.debug("The capture driver %s passed its contract.", name)
        detail = (
            f"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed"
        )
        return self._line(CheckStatus.OK, name, detail)

    def _engine(self, interface: InterfaceConfig) -> Optional[InterfaceEngine]:
        """Choose the engine that shows an interface.

        Args:
            interface (InterfaceConfig): The interface.

        Returns:
            Optional[InterfaceEngine]: The engine written, ``browser`` for a web or mobile one with none, else ``None``.
        """
        if interface.engine is not None:
            return interface.engine
        if interface.kind == InterfaceKind.DESKTOP:
            self.logger.debug("The desktop interface %s has no engine.", interface.name)
            return None
        return InterfaceEngine.BROWSER

    def _interface_lines(self, chosen: str, driver: Type[Capture]) -> List[DoctorCheck]:
        """Report the interfaces the chosen driver cannot capture.

        Args:
            chosen (str): The name of the chosen driver.
            driver (Type[Capture]): The class of the chosen driver.

        Returns:
            List[DoctorCheck]: One warning per interface it cannot capture, or one when it cannot say.

        Notes:
            - The driver is third-party code, so any failure of it is reported and never ends the run.
        """
        try:
            capabilities = CaptureFactory(driver, []).create().capabilities()
        except Exception as error:
            self.logger.warning("The capabilities of the driver %s are not read: %s.", chosen, type(error).__name__)
            detail = f"{chosen} does not report its capabilities: {type(error).__name__}"
            fix = f"Install or update {self.driver.install_hint(chosen)}."
            return [self._line(CheckStatus.WARN, self.driver.KEY, detail, fix)]
        lines: List[DoctorCheck] = []
        for interface in self.gui.interfaces:
            engine = self._engine(interface)
            if engine is not None and capabilities.fits(interface.kind, engine, CaptureOrigin.MOCK_UP):
                continue
            self.logger.warning("The driver %s cannot capture the interface %s.", chosen, interface.name)
            detail = f"{chosen} cannot capture the {interface.kind} interface on {engine or 'no engine'}"
            lines.append(self._line(CheckStatus.WARN, interface.name, detail))
        self.logger.debug("Found %d interfaces the driver cannot capture.", len(lines))
        return lines

    def _chosen_lines(self, installed: List[str]) -> List[DoctorCheck]:
        """Check the driver the project chose.

        Args:
            installed (List[str]): The names of the installed drivers.

        Returns:
            List[DoctorCheck]: A failure when it cannot be resolved, else the interfaces it cannot capture.
        """
        chosen = self.driver.chosen(self.gui)
        try:
            driver = self.driver.resolve(chosen)
        except (SECaptureDriverUnknownError, SECaptureDriverUnloadableError) as error:
            self.logger.warning("The chosen capture driver %s cannot be used: %s.", chosen, type(error).__name__)
            listed = ", ".join(installed) if installed else "none"
            detail = f"the driver {chosen} is not installed or cannot be loaded, installed drivers: {listed}"
            fix = f"Install {self.driver.install_hint(chosen)}, or set {self.driver.KEY} to an installed driver."
            return [self._line(CheckStatus.FAIL, self.driver.KEY, detail, fix)]
        return self._interface_lines(chosen, driver)

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks(self) -> List[DoctorCheck]:
        """Check the installed capture drivers, then the chosen one against the interfaces.

        Returns:
            List[DoctorCheck]: One line per installed driver, then the lines of the chosen driver.

        Notes:
            - Nothing is written. Two packages that declare one name give a single failure.
        """
        try:
            installed = self.driver.installed()
            lines = [self._driver_line(name) for name in installed]
            lines.extend(self._chosen_lines(installed))
        except SERegistryDuplicateNameError as error:
            self.logger.warning("The capture drivers are not checked: %s.", type(error).__name__)
            return [self._line(CheckStatus.FAIL, self.driver.KEY, error.cause, error.action)]
        self.logger.info("Checked the capture drivers with %d lines.", len(lines))
        return lines
