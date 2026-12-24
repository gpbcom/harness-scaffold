from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.module.adoption.capture.source.source import CaptureSource
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from hscaffold.module.adoption.screen.spec.exception import SEDrawingInputMissingError
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile


class DrawingSource(CaptureSource):
    """What the drawing of the screen specifications reads from a project (UC-F10-08 steps 2 and 3).

    Attributes:
        CONFIG_NAME (ClassVar[str]): The name of the configuration file of the project.
        root (Path): The absolute folder of the adopted project.
        logger (Logger): Logger of the source.

    Notes:
        - The files are read again on each call, and nothing is written.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the source, without reading anything.

        Args:
            root (Path): The absolute folder of the adopted project.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def config(self) -> HarnessConfig:
        """Give the validated configuration of the project.

        Returns:
            HarnessConfig: The content of ``harness.yaml``.

        Raises:
            SEDrawingInputMissingError: If the project has no ``harness.yaml``.
            SEAdoptionCaptureSourceError: If the file cannot be read or validated.
        """
        config = self._config()
        if config is None:
            self.logger.error("The project has no %s.", self.CONFIG_NAME)
            raise SEDrawingInputMissingError(
                f"The project has no {self.CONFIG_NAME}.",
                "Run hscaffold init, then run the command again.",
            )
        self.logger.debug("Gave the configuration of the project.")
        return config

    def specs_folder(self) -> str:
        """Give the specifications folder.

        Returns:
            str: ``SpecFlow.DEFAULT_FOLDER``, in POSIX form, as ``harness.yaml`` has no key for another one.
        """
        return SpecFlow.DEFAULT_FOLDER

    def retro_folder(self) -> str:
        """Give the retro-specs folder, in which the screen step writes its inventory and coverage files.

        Returns:
            str: ``specs.retro.folder``, or its default, relative to the root, in POSIX form.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        config = self._config()
        specs = config.specs if config is not None and config.specs else SpecsConfig()
        self.logger.debug("The retro-specs folder is %s.", specs.retro.folder)
        return specs.retro.folder

    def inventory(self) -> ScreenInventory:
        """Read the inventory of the screens.

        Returns:
            ScreenInventory: The screens found by the screen step.

        Raises:
            SEDrawingInputMissingError: If there is no inventory.
            SEScreenInventoryUnwritableError: If the inventory cannot be read or parsed.
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        inventory = ScreenInventoryFile(self.root, self.retro_folder()).read()
        if inventory is None:
            self.logger.error("There is no inventory of the screens.")
            raise SEDrawingInputMissingError(
                "There is no inventory of the screens.",
                "Run hscaffold adopt to find the screens, then run the command again.",
            )
        self.logger.info("Read the inventory of %d screens.", len(inventory.screens))
        return inventory

    def manifest_entries(self) -> List[ScreenshotEntry]:
        """Read the entries of the screenshots manifest written by the capture step.

        Returns:
            List[ScreenshotEntry]: The entries, as the manifest lists them.

        Raises:
            SEDrawingInputMissingError: If the manifest is missing or holds no entry.
            SESpecScreenshotManifestUnreadable: If the manifest cannot be read or validated.
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        files = ScreenshotManifestFile()
        entries = list(files.read(files.path(self.root / self.folder())).entries)
        if not entries:
            self.logger.error("There is no screenshot of the application.")
            raise SEDrawingInputMissingError(
                "There is no screenshot of the application.",
                "Run the capture step of hscaffold adopt, then run the command again.",
            )
        self.logger.info("Read %d screenshots from the manifest.", len(entries))
        return entries

    def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]:
        """Give the screenshots of one screen.

        Args:
            screen (FoundScreen): The screen.
            entries (Sequence[ScreenshotEntry]): The entries of the manifest.

        Returns:
            List[ScreenshotEntry]: The entries whose route is that of the screen, sorted by path.
        """
        return sorted((entry for entry in entries if entry.route == screen.route), key=lambda entry: entry.path)
