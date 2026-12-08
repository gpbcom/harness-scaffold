from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Union

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig


class ThrottleConfigFile:
    """The ``throttle`` object of ``.claude/harness.json``: the caps and the back-off of the API throttle (TKT-35).

    Attributes:
        KEY (str): The key of the throttle's settings in the file.
        PATH_ENV (str): The variable that names another JSON file holding the ``throttle`` object (the tests set it).
        FILE (Path): The harness's settings, ``.claude/harness.json`` of the checkout that holds this package.
        FALLBACK (Dict[str, Union[int, float]]): The values used for a key the file does not hold.
        path (Path): The file read.
        logger (Logger): Logger instance.

    Notes:
        - **The defaults the harness runs with are written once, in ``.claude/harness.json``.** ``FALLBACK`` only
          serves a file without the object or a key (REQ-T06-09, criterion 6): it sets no cap (``0``), so an agent
          takes no budget, and keeps the hold after a rate-limit answer.
        - A value that is not a number of the right kind, or is negative, is replaced by its fallback, with a warning:
          the throttle never stops an agent because its settings are wrong.
    """

    KEY: ClassVar[str] = "throttle"
    PATH_ENV: ClassVar[str] = "HS_THROTTLE_SETTINGS"
    FILE: ClassVar[Path] = HarnessCommand.REPOSITORY / ".claude" / "harness.json"
    FALLBACK: ClassVar[Dict[str, Union[int, float]]] = {
        "max_running": 0,
        "max_starts_per_minute": 0,
        "start_window_s": 60.0,
        "backoff_first_s": 30.0,
        "backoff_max_s": 600.0,
        "wait_limit_s": 1500.0,
        "max_hold_s": 7200.0,
        "poll_s": 2.0,
    }

    def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            path (Optional[Path]): The file to read. Defaults to ``HS_THROTTLE_SETTINGS``, else ``FILE``.
            logger (Optional[Logger]): Logger instance.
        """
        named = os.environ.get(self.PATH_ENV, "").strip()
        self.path = path if path else (Path(named) if named else self.FILE)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self) -> JsonTypes.Object:
        """Return the ``throttle`` object of the file, empty when the file or the object is missing or unreadable.

        Returns:
            JsonTypes.Object: The object.
        """
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.warning("The throttle settings of %s cannot be read: %s.", self.path, type(error).__name__)
            return {}
        settings = loaded.get(self.KEY) if isinstance(loaded, dict) else None
        if not isinstance(settings, dict):
            self.logger.debug("%s holds no %s object: the fallback values apply.", self.path, self.KEY)
            return {}
        return settings

    def _number(self, settings: JsonTypes.Object, key: str) -> float:
        """Return one setting as a number of at least 0, or its fallback when it is missing or wrong.

        Args:
            settings (JsonTypes.Object): The ``throttle`` object.
            key (str): The setting.

        Returns:
            float: The value.
        """
        value = settings.get(key, self.FALLBACK[key])
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            self.logger.warning(
                "Invalid %s.%s: %r. "  # noqa: E501
                "Must be a number of at least 0, so %s is used.",
                self.KEY,
                key,
                value,
                self.FALLBACK[key],
            )
            return float(self.FALLBACK[key])
        return float(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> ThrottleConfig:
        """Return the settings of the throttle.

        Returns:
            ThrottleConfig: The settings, each missing or wrong one replaced by its fallback.
        """
        settings = self._settings()
        config = ThrottleConfig(
            max_running=int(self._number(settings, "max_running")),
            max_starts_per_minute=int(self._number(settings, "max_starts_per_minute")),
            start_window_s=self._number(settings, "start_window_s"),
            backoff_first_s=self._number(settings, "backoff_first_s"),
            backoff_max_s=self._number(settings, "backoff_max_s"),
            wait_limit_s=self._number(settings, "wait_limit_s"),
            max_hold_s=self._number(settings, "max_hold_s"),
            poll_s=max(self._number(settings, "poll_s"), 0.01),
        )
        self.logger.debug("Read the throttle settings of %s: %s.", self.path, config)
        return config
