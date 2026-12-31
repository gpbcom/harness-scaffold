from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceError
from hscaffold.extension.registry.source.index.index import PackIndexFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus


class PackWithdrawalCheck:
    """The doctor's warnings about pinned packs that their pack index has now withdrawn (REQ-T01-11).

    Attributes:
        SUBJECT (ClassVar[str]): The subject of the warning when the lock or an index cannot be read.
        FIX (ClassVar[str]): What to do about a withdrawn pack.
        root (Path): The root of the project.
        index (PackIndexFile): The reader of the pack indexes.
        lock (PackLockFile): The reader of the lock.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written** to the lock, the store or ``harness.yaml``.
        - **No URL and no reason of a withdrawal is logged.**
    """

    SUBJECT: ClassVar[str] = "packs.index"
    FIX: ClassVar[str] = "Remove the pack, or replace it with another one."

    def __init__(
        self,
        root: Path,
        index: Optional[PackIndexFile] = None,
        lock: Optional[PackLockFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check, reading nothing.

        Args:
            root (Path): The root of the project.
            index (Optional[PackIndexFile]): The reader of the pack indexes, a new one when ``None``.
            lock (Optional[PackLockFile]): The reader of the lock, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.index = index if index else PackIndexFile(root)
        self.lock = lock if lock else PackLockFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Warn about the pinned packs that are withdrawn, without ever raising for a pack source.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: One warning per withdrawn pin, or one warning when the lock or an index cannot be
                read. None, with no Git run, when there is no index or no pin that records one.
        """
        if config.packs is None or not config.packs.index:
            self.logger.debug("The configuration lists no pack index.")
            return []
        try:
            pins = self.lock.read(self.root).packs
            if not any(pin.index for pin in pins):
                self.logger.debug("No pin records a pack index.")
                return []
            matches = await self.index.withdrawn(pins, config.packs.index)
        except SEPackSourceError as error:
            self.logger.warning("The withdrawn packs are not checked: %s.", type(error).__name__)
            return [
                DoctorCheck(
                    section=CheckSection.PROJECT_SCOPE,
                    status=CheckStatus.WARN,
                    subject=self.SUBJECT,
                    detail=error.cause,
                    fix=error.action,
                )
            ]
        self.logger.info("Checked the pinned packs: %d withdrawn.", len(matches))
        return [
            DoctorCheck(
                section=CheckSection.PROJECT_SCOPE,
                status=CheckStatus.WARN,
                subject=match.entry.name,
                detail=f"withdrawn from the pack index {match.index}: {match.entry.withdrawn}",
                fix=self.FIX,
            )
            for match in matches
        ]
