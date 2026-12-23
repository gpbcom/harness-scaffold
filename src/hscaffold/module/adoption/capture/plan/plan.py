from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.adoption.capture.target.target import ApplicationTarget


class ApplicationShotPlan:
    """The shots to take of a running application: one per screen, state, device and theme.

    Attributes:
        OWNER (ClassVar[str]): The folder of the application screenshots, below the screenshots folder.
        SEPARATOR_PATTERN (ClassVar[str]): Matches a run of characters that a file name does not keep.
        FALLBACK_STEM (ClassVar[str]): The stem of a name that keeps no character.
        screen (Optional[str]): Plan only this screen.
        device (Optional[str]): Plan only on this device.
        theme (Optional[str]): Plan only in this theme.
        logger (Logger): The logger of the class.
    """

    OWNER: ClassVar[str] = "application"
    SEPARATOR_PATTERN: ClassVar[str] = r"[^a-z0-9]+"
    FALLBACK_STEM: ClassVar[str] = "screen"

    def __init__(
        self,
        screen: Optional[str] = None,
        device: Optional[str] = None,
        theme: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the plan with its filters.

        Args:
            screen (Optional[str]): Plan only this screen.
            device (Optional[str]): Plan only on this device.
            theme (Optional[str]): Plan only in this theme.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.screen = screen
        self.device = device
        self.theme = theme

    ############################
    # Internal Helpers Methods #
    ############################

    def _wants(self, wanted: Optional[str], name: str) -> bool:
        """Tell whether a filter keeps a name.

        Args:
            wanted (Optional[str]): The filter, ``None`` for none.
            name (str): The screen, device or theme name.

        Returns:
            bool: True when there is no filter or it names exactly this one.
        """
        keep = wanted is None or wanted == name
        self.logger.debug("The filter %s the name %s.", "keeps" if keep else "drops", name)
        return keep

    def _shot(
        self,
        target: ApplicationTarget,
        device: DeviceConfig,
        theme: str,
        folder: str,
        capture: CaptureConfig,
    ) -> ApplicationShot:
        """Build the shot of one target on one device in one theme.

        Args:
            target (ApplicationTarget): The screen and state.
            device (DeviceConfig): The device.
            theme (str): The theme.
            folder (str): The screenshots folder.
            capture (CaptureConfig): The capture settings.

        Returns:
            ApplicationShot: The shot, with its path and the digest of its sources.
        """
        where = f"{target.account}/" if target.account else ""
        name = f"{self.stem(target.screen)}-{self.stem(target.state)}-{device.name}-{theme}.png"
        path = f"{folder.rstrip('/')}/{self.OWNER}/{where}{name}"
        self.logger.debug("Planned the shot %s.", path)
        return ApplicationShot(
            path=path,
            screen=target.screen,
            route=target.route,
            state=target.state,
            account=target.account,
            interface=target.interface,
            device=device.name,
            theme=theme,
            sources=self.sources(target, device, theme, capture),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def stem(self, name: str) -> str:
        """Turn a name into the part of a file name it gives.

        Args:
            name (str): The name of a screen or a state.

        Returns:
            str: The name in lower case with its other characters dashed, ``FALLBACK_STEM`` when nothing is left.
        """
        stem = re.sub(self.SEPARATOR_PATTERN, "-", name.lower()).strip("-")
        if not stem:
            self.logger.debug("The name %r keeps no character.", name)
            return self.FALLBACK_STEM
        return stem

    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str:
        """Give the digest of everything a shot comes from.

        Args:
            target (ApplicationTarget): The screen and state.
            device (DeviceConfig): The device.
            theme (str): The theme.
            capture (CaptureConfig): The capture settings.

        Returns:
            str: ``sha256:`` then the hexadecimal digest.
        """
        document = {
            "route": target.route,
            "state": target.state,
            "account": target.account,
            "interface": target.interface,
            "device": device.model_dump(mode="json"),
            "theme": theme,
            "locale": capture.locale,
            "timezone": capture.timezone,
            "clock": capture.clock,
        }
        digest = hashlib.sha256(json.dumps(document, sort_keys=True).encode("utf-8")).hexdigest()
        self.logger.debug("Computed the sources digest of the route %s.", target.route)
        return f"sha256:{digest}"

    def shots(
        self,
        targets: Sequence[ApplicationTarget],
        interfaces: Sequence[InterfaceConfig],
        folder: str,
        capture: CaptureConfig,
    ) -> List[ApplicationShot]:
        """List the shots of the targets, by target, then device, then theme.

        Args:
            targets (Sequence[ApplicationTarget]): The screens and states found.
            interfaces (Sequence[InterfaceConfig]): The declared interfaces.
            folder (str): The screenshots folder.
            capture (CaptureConfig): The capture settings.

        Returns:
            List[ApplicationShot]: The shots, the first one kept when two have the same path.
        """
        declared = {interface.name: interface for interface in interfaces}
        shots: Dict[str, ApplicationShot] = {}
        for target in targets:
            interface = declared.get(target.interface)
            if interface is None:
                self.logger.debug("Skipped %s: no interface %s is declared.", target.screen, target.interface)
                continue
            if not self._wants(self.screen, target.screen):
                continue
            for device in [item for item in interface.devices if self._wants(self.device, item.name)]:
                for theme in [item for item in interface.themes if self._wants(self.theme, item)]:
                    shot = self._shot(target, device, theme, folder, capture)
                    if shots.setdefault(shot.path, shot) is not shot:
                        self.logger.debug("Skipped a duplicate of the path %s.", shot.path)
        self.logger.info("Built %d shots.", len(shots))
        return list(shots.values())
