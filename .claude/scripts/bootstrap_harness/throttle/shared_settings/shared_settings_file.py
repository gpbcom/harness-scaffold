from __future__ import annotations

# Standard library imports
import hashlib
import json
import os
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig


class SharedSettingsFile:
    """The throttle settings each repository publishes in the machine's throttle folder (TKT-35, D41).

    Attributes:
        SUBFOLDER (str): The folder of the published settings, below the throttle's folder.
        KEY_LENGTH (int): The length of the hash of a repository that names its file.
        logger (Logger): Logger instance.

    Notes:
        - Each repository keeps its settings in its own ``.claude/harness.json`` and publishes them here, so that
          one throttle serves every repository of the machine.
        - **Where two repositories differ, the stricter value wins**: the smaller cap, the longer wait.
        - Settings published longer ago than the reader's ``max_hold_s`` belong to no live run and are ignored.
        - A repository alone gets its own settings back unchanged (D47).
    """

    SUBFOLDER: ClassVar[str] = "settings"
    KEY_LENGTH: ClassVar[int] = 16

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the settings file.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _number(self, value: JsonTypes.Value) -> bool:
        """Return whether a value is a non-negative number, a bool excluded.

        Args:
            value (JsonTypes.Value): The value read.

        Returns:
            bool: True for a non-negative int or float.
        """
        return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0

    def _float(self, throttle: Dict[str, JsonTypes.Value], key: str) -> float:
        """Return a validated number of a ``throttle`` object as a float.

        Args:
            throttle (Dict[str, JsonTypes.Value]): The ``throttle`` object, already validated.
            key (str): The setting.

        Returns:
            float: The number, 0.0 for anything else.
        """
        value = throttle.get(key)
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0.0

    def _smallest(self, values: List[int]) -> int:
        """Return the smallest non-zero value, or 0 when all are 0.

        Args:
            values (List[int]): The caps, 0 meaning no cap.

        Returns:
            int: The strictest cap.
        """
        capped = [value for value in values if value > 0]
        return min(capped) if capped else 0

    def _read(self, path: Path) -> Optional[Dict[str, JsonTypes.Value]]:
        """Return a published file's content, or None with a warning when it is unusable.

        Args:
            path (Path): The file.

        Returns:
            Optional[Dict[str, JsonTypes.Value]]: The JSON object, or None.
        """
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.warning("The published settings %s cannot be read: %s.", path.name, type(error).__name__)
            return None
        if not isinstance(loaded, dict):
            self.logger.warning("The published settings %s are no JSON object: they are skipped.", path.name)
            return None
        return loaded

    def _config(self, path: Path, throttle: JsonTypes.Value) -> Optional[ThrottleConfig]:
        """Return the settings of a ``throttle`` object, or None with a warning when it is invalid.

        Args:
            path (Path): The file it comes from.
            throttle (JsonTypes.Value): The ``throttle`` value read.

        Returns:
            Optional[ThrottleConfig]: The settings, or None.
        """
        keys = [
            "max_running",
            "max_starts_per_minute",
            "start_window_s",
            "backoff_first_s",
            "backoff_max_s",
            "wait_limit_s",
            "max_hold_s",
            "poll_s",
        ]
        if not isinstance(throttle, dict) or not all(self._number(throttle.get(key)) for key in keys):
            self.logger.warning("The published settings %s hold no valid throttle: they are skipped.", path.name)
            return None
        return ThrottleConfig(
            int(self._float(throttle, "max_running")),
            int(self._float(throttle, "max_starts_per_minute")),
            self._float(throttle, "start_window_s"),
            self._float(throttle, "backoff_first_s"),
            self._float(throttle, "backoff_max_s"),
            self._float(throttle, "wait_limit_s"),
            self._float(throttle, "max_hold_s"),
            self._float(throttle, "poll_s"),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, folder: Path, repository: str) -> Path:
        """Return the file a repository publishes its settings in.

        Args:
            folder (Path): The throttle's folder.
            repository (str): The repository's key.

        Returns:
            Path: The file, named after the hash of the repository.
        """
        key = hashlib.sha256(repository.encode("utf-8")).hexdigest()[: self.KEY_LENGTH]
        return folder / self.SUBFOLDER / f"{key}.json"

    def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None:
        """Publish a repository's settings at once: a temporary file, then renamed over its file.

        Args:
            folder (Path): The throttle's folder.
            repository (str): The repository's key.
            config (ThrottleConfig): Its settings.
            now (Optional[float]): The time of publication. Defaults to the current time.

        Raises:
            OSError: When the folder cannot be written.
        """
        target = self.path(folder, repository)
        target.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "repository": repository,
            "seen_at": now if now is not None else time.time(),
            "throttle": {
                "max_running": config.max_running,
                "max_starts_per_minute": config.max_starts_per_minute,
                "start_window_s": config.start_window_s,
                "backoff_first_s": config.backoff_first_s,
                "backoff_max_s": config.backoff_max_s,
                "wait_limit_s": config.wait_limit_s,
                "max_hold_s": config.max_hold_s,
                "poll_s": config.poll_s,
            },
        }
        temporary = target.parent / f"{target.name}.{os.getpid()}.tmp"
        temporary.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        os.replace(temporary, target)
        self.logger.debug("Published the throttle settings of %s in %s.", repository, target.name)

    def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]:
        """Return the settings published recently, in file-name order.

        Args:
            folder (Path): The throttle's folder.
            own (ThrottleConfig): The reader's settings, whose ``max_hold_s`` says how recent.
            now (Optional[float]): The current time. Defaults to the current time.

        Returns:
            List[ThrottleConfig]: The settings of the files that are valid and not stale.
        """
        moment = now if now is not None else time.time()
        found: List[ThrottleConfig] = []
        try:
            paths = sorted((folder / self.SUBFOLDER).glob("*.json"))
        except OSError as error:
            self.logger.warning("The published settings of %s cannot be listed: %s.", folder, type(error).__name__)
            return found
        for path in paths:
            loaded = self._read(path)
            if loaded is None:
                continue
            seen_at = loaded.get("seen_at")
            if not isinstance(seen_at, (int, float)) or isinstance(seen_at, bool):
                self.logger.warning("The published settings %s have no seen_at: they are skipped.", path.name)
                continue
            if moment - seen_at > own.max_hold_s:
                self.logger.debug("The published settings %s are stale: they are skipped.", path.name)
                continue
            config = self._config(path, loaded.get("throttle"))
            if config is not None:
                found.append(config)
        self.logger.debug("%d recent settings are published in %s.", len(found), folder)
        return found

    def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig:
        """Return the reader's settings merged with those every repository published, the stricter value winning.

        Args:
            folder (Path): The throttle's folder.
            own (ThrottleConfig): The reader's settings.
            now (Optional[float]): The current time. Defaults to the current time.

        Returns:
            ThrottleConfig: The merged settings, equal to ``own`` when nothing else is published.
        """
        every = [own, *self.published(folder, own, now)]
        merged = ThrottleConfig(
            self._smallest([config.max_running for config in every]),
            self._smallest([config.max_starts_per_minute for config in every]),
            max(config.start_window_s for config in every),
            max(config.backoff_first_s for config in every),
            max(config.backoff_max_s for config in every),
            own.wait_limit_s,
            own.max_hold_s,
            own.poll_s,
        )
        self.logger.debug("Merged the throttle settings of %d repositories.", len(every))
        return merged
