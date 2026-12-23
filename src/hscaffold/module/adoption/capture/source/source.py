from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.module.adoption.capture.target.target import ApplicationTarget
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureSourceError
from hscaffold.module.adoption.screen.exception import SEScreenInventoryUnwritableError
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots


class CaptureSource:
    """What a capture of an application reads from its ``harness.yaml`` and its screen inventory (UC-F10-07).

    Attributes:
        CONFIG_NAME (ClassVar[str]): The name of the configuration file of the project.
        root (Path): The absolute folder of the adopted project.
        logger (Logger): Logger of the source.

    Notes:
        - **No credential is ever read** (REQ-T08-03): of an account, only its name and kind are given.
        - An account with no kind, or ``kind: real``, loads and is given as written, so that the guard can name it
          (BR-F10-06). No error of the models has to be mapped for it.
        - An account of any other kind is refused by the models, so the configuration cannot be used.
        - The files are read again on each call, and nothing is written.
    """

    CONFIG_NAME: ClassVar[str] = "harness.yaml"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the source, without reading anything.

        Args:
            root (Path): The absolute folder of the adopted project.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self) -> Optional[HarnessConfig]:
        """Read the configuration of the project.

        Returns:
            Optional[HarnessConfig]: The configuration, ``None`` when the project has no ``harness.yaml``.

        Raises:
            SEAdoptionCaptureSourceError: If the file cannot be read or validated.
        """
        path = self.root / self.CONFIG_NAME
        if not path.exists():
            self.logger.debug("The project has no %s.", self.CONFIG_NAME)
            return None
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidModelException) as error:
            self.logger.error("Cannot use the configuration of the project: %s.", type(error).__name__)
            raise SEAdoptionCaptureSourceError(
                f"Cannot use {self.CONFIG_NAME} to capture the screens.",
                f"Repair {self.CONFIG_NAME}, then run the command again.",
            ) from error
        self.logger.debug("Read the configuration of the project.")
        return config

    ############################
    # Publicly Exposed Methods #
    ############################

    def interfaces(self) -> List[InterfaceConfig]:
        """Give the declared graphical interfaces.

        Returns:
            List[InterfaceConfig]: ``gui.interfaces``, empty without a configuration or a graphical interface.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        config = self._config()
        interfaces = list(config.gui.interfaces) if config is not None and config.gui is not None else []
        self.logger.info("Read %d graphical interfaces.", len(interfaces))
        return interfaces

    def settings(self) -> CaptureConfig:
        """Give the capture settings.

        Returns:
            CaptureConfig: ``gui.capture``, or the defaults of its section when absent.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        config = self._config()
        if config is not None and config.gui is not None and config.gui.capture is not None:
            self.logger.debug("Read the capture settings.")
            return config.gui.capture
        self.logger.debug("The capture settings are the defaults.")
        return CaptureConfig()

    def folder(self) -> str:
        """Give the screenshots folder, by the rule of ``SpecScreenshots.screenshots_folder``.

        Returns:
            str: ``gui.screenshots.folder`` when set, else the default below the specifications folder, relative to the
                root.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        config = self._config()
        screenshots = config.gui.screenshots if config is not None and config.gui is not None else None
        if screenshots is not None and screenshots.folder:
            self.logger.debug("The screenshots folder is set in harness.yaml.")
            return screenshots.folder
        self.logger.debug("The screenshots folder is the default one.")
        return f"{SpecScreenshots.DEFAULT_FOLDER}/{SpecScreenshots.DEFAULT_SCREENSHOTS}"

    def accounts(self) -> List[Tuple[str, Optional[str]]]:
        """Give the name and the declared kind of each account, in the order written.

        Returns:
            List[Tuple[str, Optional[str]]]: The pairs of ``gui.adopt.accounts``, the kind ``None`` when not declared.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated.
        """
        config = self._config()
        adopt = config.gui.adopt if config is not None and config.gui is not None else None
        accounts = [
            (account.name, None if account.kind is None else account.kind.value)
            for account in (adopt.accounts if adopt is not None else [])
        ]
        self.logger.info("Read %d accounts.", len(accounts))
        return accounts

    def base_url(self) -> str:
        """Give the address of the application.

        Returns:
            str: ``gui.adopt.base-url``.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration cannot be read or validated, or gives no address.
        """
        config = self._config()
        adopt = config.gui.adopt if config is not None and config.gui is not None else None
        if adopt is None or not adopt.base_url:
            self.logger.error("The address of the application is not given.")
            raise SEAdoptionCaptureSourceError(
                f"gui.adopt.base-url is not given in {self.CONFIG_NAME}.",
                "Give the address the application answers at, then run the command again.",
            )
        self.logger.debug("Read the address of the application.")
        return adopt.base_url

    def targets(self) -> List[ApplicationTarget]:
        """Give one target per screen and state of the screen inventory, in its order.

        Returns:
            List[ApplicationTarget]: The targets, empty without a graphical interface or an inventory.

        Raises:
            SEAdoptionCaptureSourceError: If the configuration or the inventory cannot be read or validated.

        Notes:
            - The inventory names a screen by its route, and may name several accounts: the first one is taken.
            - Each screen of the inventory names its interface.
        """
        config = self._config()
        if config is None or config.gui is None or not config.gui.is_declared:
            self.logger.info("No graphical interface is declared, so there is no target.")
            return []
        specs = config.specs if config.specs else SpecsConfig()
        try:
            inventory = ScreenInventoryFile(self.root, specs.retro.folder).read()
            screens = inventory.screens if inventory is not None else []
            targets = [
                ApplicationTarget(
                    screen=screen.route,
                    route=screen.route,
                    state=state,
                    account=screen.accounts[0] if screen.accounts else None,
                    interface=screen.interface,
                )
                for screen in screens
                for state in screen.states
            ]
        except (SEScreenInventoryUnwritableError, SEInvalidModelException) as error:
            self.logger.error("Cannot use the screen inventory: %s.", type(error).__name__)
            raise SEAdoptionCaptureSourceError(
                "Cannot use the screen inventory to capture the screens.",
                "Repair it or remove it, then run the command again.",
            ) from error
        self.logger.info("Read %d targets from %d screens.", len(targets), len(screens))
        return targets
