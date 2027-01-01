from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.module.lifecycle.override.exception import (
    SEProposeControlError,
    SEProposeLockedError,
    SEProposeScanError,
)


class OverrideCheck:
    """The checks of an override at the target level: locked keys, controls and the safety scan.

    Attributes:
        CONTROL_FILES (ClassVar[Tuple[str, ...]]): The names of the files that hold controls.
        CONTROL_FOLDERS (ClassVar[Tuple[str, ...]]): The names of the folders whose files are controls.
        scan (SafetyScan): The safety scan.
        overrides (OverrideFolder): Reads an override as generation does; it reads no file of a project.
        logger (Logger): The logger of the check.

    Notes:
        - **A message and a log line never quote the override or a scanned line.**
    """

    CONTROL_FILES: ClassVar[Tuple[str, ...]] = ("hooks.json", "settings.json")
    CONTROL_FOLDERS: ClassVar[Tuple[str, ...]] = ("hook", "hooks")

    def __init__(self, scan: Optional[SafetyScan] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            scan (Optional[SafetyScan]): The safety scan, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.scan = scan if scan else SafetyScan()
        self.overrides = OverrideFolder(Path())
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def control_of(self, target: str) -> Optional[str]:
        """Give the control a target is.

        Args:
            target (str): The POSIX path of the target.

        Returns:
            Optional[str]: The file name of the control, or ``None`` when the target is none.
        """
        path = PurePosixPath(target)
        if path.name in self.CONTROL_FILES or set(path.parts[:-1]) & set(self.CONTROL_FOLDERS):
            self.logger.debug("The target %s is a control.", target)
            return path.name
        return None

    def check_controls(self, target: str, text: str) -> None:
        """Check that an override removes no control.

        Args:
            target (str): The POSIX path of the target.
            text (str): The content of the override.

        Raises:
            SEProposeControlError: If the target is a control and the override is refused or does not extend it.

        Notes:
            - The override is read as generation reads it: only the header in the comment of the target's type
              extends, a bare header replaces.
        """
        control = self.control_of(target)
        if control is None:
            return
        action = f"Start it with the header '{self.overrides.header(target)}', so that it only adds to the control."
        try:
            mode = self.overrides.parse(target, text).mode
        except SEOverrideInvalid as error:
            self.logger.error("The override of the control %s is refused: %s.", control, type(error).__name__)
            cause = f"The override of {target} of the control {control} is not valid."
            raise SEProposeControlError(cause, action) from error
        if mode != OverrideMode.EXTEND:
            self.logger.error("The override of %s removes the control %s.", target, control)
            raise SEProposeControlError(f"The override of {target} replaces the control {control}.", action)
        self.logger.debug("The override of %s extends the control %s.", target, control)

    def check_scan(self, target: str, text: str) -> None:
        """Check that the safety scan finds nothing in an override.

        Args:
            target (str): The POSIX path of the target.
            text (str): The content of the override.

        Raises:
            SEProposeScanError: If the scan has a finding.
        """
        findings = self.scan.scan(target, text)
        if findings:
            checks = ", ".join(sorted({finding.check for finding in findings}))
            self.logger.error("The override of %s fails the safety scan: %s.", target, checks)
            raise SEProposeScanError(
                f"The override of {target} fails the safety scan: {checks}.",
                "Remove what the scan names from the override, then propose it again.",
            )
        self.logger.debug("The override of %s passes the safety scan.", target)

    def check_locked(self, relative: str, level: OverrideLevel, company: Optional[CompanyConfig]) -> None:
        """Check that no key the company locked is proposed to the project.

        Args:
            relative (str): The path of the override below its overrides folder.
            level (OverrideLevel): The target level.
            company (Optional[CompanyConfig]): The company configuration the project extends, if any.

        Raises:
            SEProposeLockedError: If the level is the project and the company locked the key.
        """
        if level == OverrideLevel.PROJECT and company is not None and company.is_locked(relative):
            self.logger.error("The company locked %s, proposed to the project.", relative)
            raise SEProposeLockedError(
                f"The company locked the key of {relative}.",
                "Propose it to the company with --to company.",
            )
        self.logger.debug("No locked key refuses %s at the %s level.", relative, level.value)

    def check(
        self, relative: str, target: str, text: str, level: OverrideLevel, company: Optional[CompanyConfig]
    ) -> None:
        """Run every check of an override at the target level.

        Args:
            relative (str): The path of the override below its overrides folder.
            target (str): The POSIX path of the target.
            text (str): The content of the override.
            level (OverrideLevel): The target level.
            company (Optional[CompanyConfig]): The company configuration the project extends, if any.

        Raises:
            SEProposeLockedError: If the company locked the key and the level is the project.
            SEProposeControlError: If the override removes a control.
            SEProposeScanError: If the safety scan has a finding.
        """
        self.check_locked(relative, level, company)
        self.check_controls(target, text)
        self.check_scan(target, text)
        self.logger.info("The override of %s passes the checks at the %s level.", target, level.value)
