from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.config.people.settings.exception import SEPersonalSettingsError
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class PlainAccount:
    """The account of the person who stated who they are, on plain Git.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the harness file of the repository folder.
        root (Path): The repository folder.
        settings (PersonalSettingsFile): The personal settings of the person at the machine.
        logger (Logger): The logger of the reader.

    Notes:
        - **It runs no Git and never reads ``git config``**: the handle is the one the person stated.
        - A missing file is tested before it is loaded, as the loader logs a missing file at ``ERROR``.
        - Nothing is read until ``read`` is called, and it reads again at each call.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self, root: Path, settings: Optional[PersonalSettingsFile] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The repository folder.
            settings (Optional[PersonalSettingsFile]): The personal settings, the machine's by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.settings = settings if settings is not None else PersonalSettingsFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> Optional[GitAccount]:
        """Give the account of the person stated in the personal settings.

        Returns:
            Optional[GitAccount]: The account of the active person of ``team.people`` whose id is ``team.me``, or
                ``None`` when nothing can be given.
        """
        path = self.root / self.CONFIG_FILE
        if not path.exists():
            self.logger.debug("There is no %s: no account is stated.", path)
            return None
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning("The file %s cannot be used: %s.", path, type(error).__name__)
            return None
        if config.team is None:
            self.logger.debug("The file %s has no team: no account is stated.", path)
            return None
        try:
            person_id = self.settings.read().team.me
        except SEPersonalSettingsError as error:
            self.logger.warning("The personal settings cannot be used: %s.", type(error).__name__)
            return None
        if person_id is None:
            self.logger.debug("No person is stated in the personal settings.")
            return None
        person = config.team.person(person_id)
        if person is None or not person.active:
            self.logger.debug("The stated person is unknown or has left the team.")
            return None
        self.logger.debug("The stated person is %s.", person.id)
        return GitAccount(login=person.git_account, display_name=person.name, kind=GitAccountKind.PERSON)
