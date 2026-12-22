from __future__ import annotations

# Standard library imports
import hashlib
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Union

# First-party imports
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotMockupMissing


class ScreenshotSources:
    """The digest of what a screenshot is drawn from.

    Attributes:
        DIGEST_NAME (ClassVar[str]): The prefix of a digest, the name of its algorithm.
        logger (Logger): The logger of the class.
    """

    DIGEST_NAME: ClassVar[str] = "sha256"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the sources of the screenshots.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str:
        """Compute the digest of one screenshot's inputs.

        Args:
            mockup (Path): The mock-up the screenshot is drawn from.
            device (DeviceConfig): The device.
            theme (str): The theme.
            capture (CaptureConfig): The capture settings.

        Returns:
            str: ``sha256:`` and the hexadecimal digest.

        Raises:
            SESpecScreenshotMockupMissing: When the mock-up is not a file.

        Notes:
            - It hashes the mock-up bytes, then a stable JSON of the device, the theme and the clock, locale and time
              zone. The timeout, the engine version, a date and the machine never enter it.
        """
        if not mockup.is_file():
            self.logger.error("The mock-up %s is not a file.", mockup)
            raise SESpecScreenshotMockupMissing(
                f"{mockup} is not a file.",
                "Generate the mock-ups before taking the screenshots.",
            )
        fields: Dict[str, Union[str, int, float, bool]] = {
            "device": device.name,
            "width-px": device.width_px,
            "height-px": device.height_px,
            "scale-factor": device.scale_factor,
            "mobile": device.mobile,
            "theme": theme,
            "clock": capture.clock,
            "locale": capture.locale,
            "timezone": capture.timezone,
        }
        digest = hashlib.sha256()
        digest.update(mockup.read_bytes())
        digest.update(json.dumps(fields, sort_keys=True, ensure_ascii=True).encode("utf-8"))
        self.logger.debug("Digested the screenshot inputs of %s.", mockup)
        return f"{self.DIGEST_NAME}:{digest.hexdigest()}"
