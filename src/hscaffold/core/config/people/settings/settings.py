from __future__ import annotations

# Standard library imports
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import Mapping, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.config.people.settings.exception import (
    SEPersonalSettingsInvalid,
    SEPersonalSettingsUnreadable,
    SEPersonalSettingsUnwritable,
)
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.personal.settings import PersonalSettings
from hscaffold.model.core.config.personal.team.team import PersonalTeam


class PersonalSettingsFile:
    """The personal settings file of the person at the machine, outside every project folder.

    Attributes:
        home (Path): The home folder of the person.
        environment (Mapping[str, str]): The environment variables.
        platform (str): The name of the system, as ``sys.platform`` gives it.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file is ever logged**, only its path and the names of the errors.
        - The file is ``<home>/.config/hscaffold/settings.yaml`` on Linux and other systems, under
          ``Library/Application Support`` on macOS, and in ``APPDATA`` on Windows.
        - Recording the person replaces ``team.me`` only: the other sections, ``method`` included, are kept.
    """

    def __init__(
        self,
        home: Optional[Path] = None,
        environment: Optional[Mapping[str, str]] = None,
        platform: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader and writer of the file.

        Args:
            home (Optional[Path]): The home folder, ``Path.home()`` by default.
            environment (Optional[Mapping[str, str]]): The environment variables, ``os.environ`` by default.
            platform (Optional[str]): The name of the system, ``sys.platform`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.home = home if home is not None else Path.home()
        self.environment = environment if environment is not None else os.environ
        self.platform = platform if platform is not None else sys.platform
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Return the path of the personal settings file for the system.

        Returns:
            Path: The path of ``settings.yaml``, which may not exist.
        """
        self.logger.debug("Finding the personal settings file on %s.", self.platform)
        if self.platform == "darwin":
            return self.home / "Library" / "Application Support" / "hscaffold" / "settings.yaml"
        if self.platform == "win32":
            appdata = self.environment.get("APPDATA")
            if appdata and self.home == Path.home():
                return Path(appdata) / "hscaffold" / "settings.yaml"
            return self.home / "AppData" / "Roaming" / "hscaffold" / "settings.yaml"
        return self.home / ".config" / "hscaffold" / "settings.yaml"

    def read(self) -> PersonalSettings:
        """Read and validate the personal settings.

        Returns:
            PersonalSettings: The settings, empty for a missing or empty file.

        Raises:
            SEPersonalSettingsUnreadable: If the file cannot be read, decoded or parsed.
            SEPersonalSettingsInvalid: If a key or a value of the file is refused.
        """
        path = self.path()
        self.logger.debug("Reading the personal settings %s.", path)
        if not path.exists():
            self.logger.debug("The personal settings %s do not exist.", path)
            return PersonalSettings()
        try:
            data: JsonValue = HarnessConfigFile().read_data(path)
        except SEHarnessFileError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPersonalSettingsUnreadable(
                f"Cannot read {path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        if data is None:
            return PersonalSettings()
        try:
            return PersonalSettings.model_validate(data)
        except (SEInvalidHarnessConfigException, ValidationError) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            cause = error.cause if isinstance(error, SEInvalidHarnessConfigException) else "a value is refused."
            action = error.action if isinstance(error, SEInvalidHarnessConfigException) else "Check the file."
            raise SEPersonalSettingsInvalid(f"{path}: {cause}", action) from error

    def record_me(self, person_id: str) -> bool:
        """Record the id of the person at the machine.

        Args:
            person_id (str): The id of a person of ``team.people``.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the id.

        Raises:
            SEPersonalSettingsUnreadable: If the file exists and cannot be read.
            SEPersonalSettingsInvalid: If the file or the id is refused.
            SEPersonalSettingsUnwritable: If the folder or the file cannot be written.
        """
        path = self.path()
        self.logger.debug("Recording the person at the machine in %s.", path)
        current = self.read()
        try:
            settings = current.model_copy(update={"team": PersonalTeam(me=person_id)})
        except SEInvalidHarnessConfigException as error:
            self.logger.error("Refused the id to record in %s: %s.", path, type(error).__name__)
            raise SEPersonalSettingsInvalid(f"{path}: {error.cause}", error.action) from error
        if current == settings:
            self.logger.info("The personal settings %s already hold the id.", path)
            return False
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            HarnessConfigFile().write(settings, path)
        except (OSError, SEHarnessFileError) as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEPersonalSettingsUnwritable(
                f"Cannot write {path}.",
                "Check that the folder exists and that you may write to it.",
            ) from error
        self.logger.info("Recorded the person at the machine in %s.", path)
        return True
