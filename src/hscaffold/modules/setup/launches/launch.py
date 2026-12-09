from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.modules.setup.replays.replay import SetupReplay
from hscaffold.modules.setup.wizards.wizard import SetupWizard


class SetupLaunch:
    """The start of ``hscaffold init``: the wizard, or the replay when a configuration file is given.

    Attributes:
        folder (Path): The project folder.
        config_path (Optional[Path]): The ``--config`` file, ``None`` for the wizard.
        version (str): The engine version.
        logger (Logger): The logger of the launch.

    Notes:
        - It is no ``Runnable``: its public method is ``launch``.
        - It exists so that the command class holds no branch.
    """

    def __init__(
        self,
        folder: Optional[Path] = None,
        config_path: Optional[Path] = None,
        version: str = "",
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the launch.

        Args:
            folder (Optional[Path]): The project folder, the current folder when ``None``.
            config_path (Optional[Path]): The configuration file to replay, ``None`` for the wizard.
            version (str): The engine version.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder if folder is not None else Path.cwd()
        self.config_path = config_path
        self.version = version
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def launch(self) -> ExitCode:
        """Start the wizard, or the replay when a configuration file is given.

        Returns:
            ExitCode: The exit code of the wizard or of the replay.

        Notes:
            - The exceptions of the wizard and of the replay pass unchanged.
        """
        if self.config_path is None:
            self.logger.debug("No configuration file: starting the wizard in %s.", self.folder)
            return SetupWizard(self.folder, self.version).init()
        self.logger.debug("Configuration file %s: starting the replay in %s.", self.config_path, self.folder)
        engine_version = self.version if self.version else None
        return SetupReplay(self.folder, self.config_path, engine_version=engine_version).replay()
