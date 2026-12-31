from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.module.lifecycle.company.exception import SECompanyError
from hscaffold.module.lifecycle.company.update.update import CompanyUpdate


class CompanyVersionCheck:
    """The doctor's warning about a newer version of the company configuration (REQ-T01-13).

    Attributes:
        SUBJECT (ClassVar[str]): The subject of the warning.
        FIX (ClassVar[str]): What to do about a newer version.
        root (Path): The root of the project.
        update (CompanyUpdate): What looks for a newer version.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written**, and the preview it fetches is discarded.
        - **No URL is logged.**
    """

    SUBJECT: ClassVar[str] = "company configuration"
    FIX: ClassVar[str] = "Run: hscaffold company update"

    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None:
        """Create the check, reading nothing.

        Args:
            root (Path): The root of the project.
            update (Optional[CompanyUpdate]): What looks for a newer version, a new one on the root when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.update = update if update else CompanyUpdate(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _warning(self, detail: str, fix: str) -> DoctorCheck:
        """Build the warning of the check.

        Args:
            detail (str): What was found.
            fix (str): What to do.

        Returns:
            DoctorCheck: The warning.
        """
        return DoctorCheck(
            section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=self.SUBJECT, detail=detail, fix=fix
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Warn when the company repository has a newer version than the pinned one, without ever raising for it.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: One warning for a newer version or a source that cannot be read, none otherwise.
        """
        reference = config.company
        if reference is None:
            self.logger.debug("The project extends no company configuration.")
            return []
        try:
            preview = await self.update.newer()
        except (SEPackSourceError, SECompanyError) as error:
            self.logger.warning("The company versions cannot be read: %s.", type(error).__name__)
            return [self._warning(error.cause, error.action)]
        if preview is None:
            self.logger.debug("The company configuration is up to date.")
            return []
        self.update.source.discard(preview)
        self.logger.warning("A newer company version than the pinned one exists.")
        detail = f"{reference.url}: {preview.pin.version} is available, {reference.version} is pinned"
        return [self._warning(detail, self.FIX)]
