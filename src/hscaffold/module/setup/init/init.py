from __future__ import annotations

# Standard library imports
import signal
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.init.flow import InitFlow
from hscaffold.module.setup.init.replay.replay import SetupReplay
from hscaffold.module.setup.init.resume.interruption.interruption import SetupInterruption


class SetupLaunch:
    """The start of ``hscaffold init``: the resume, the setup flow, or the replay when a configuration file is given.

    Attributes:
        folder (Path): The project folder.
        config_path (Optional[Path]): The ``--config`` file, ``None`` for the wizard.
        version (str): The engine version.
        logger (Logger): The logger of the launch.

    Notes:
        - It is no ``Runnable``: its public method is ``launch``.
        - It exists so that the command class holds no branch.
        - ``launch`` is awaited by the one ``asyncio.run`` of the command.
        - **Ctrl+C raises ``KeyboardInterrupt`` where the setup stands**, as before ``asyncio.run``: the handler
          ``asyncio.run`` installs would only cancel the main task, which a question waiting for its answer and the
          steps that write files never notice.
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
    # Internal Helpers Methods #
    ############################

    def _keep_interrupt(self) -> None:
        """Make Ctrl+C raise ``KeyboardInterrupt`` again, in place of the handler of ``asyncio.run``."""
        try:
            signal.signal(signal.SIGINT, signal.default_int_handler)
        except ValueError as error:
            self.logger.debug("Ctrl+C keeps its handler outside the main thread: %s.", type(error).__name__)
            return
        self.logger.debug("Ctrl+C raises KeyboardInterrupt during the setup.")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def launch(self) -> ExitCode:
        """Resume an interrupted setup, else start the whole setup, or the replay with a configuration file.

        Returns:
            ExitCode: The exit code of the resume, of the setup flow or of the replay.

        Notes:
            - An interrupted setup is resumed first, before any question and before the replay reads its file.
            - Without a configuration file, ``InitFlow`` runs the whole interactive setup, and a Ctrl+C there
              ends with exit code 130.
            - The exceptions of the resume, the flow and the replay pass unchanged.
        """
        self._keep_interrupt()
        engine_version = self.version if self.version else None
        roots = ScopeRoots(project=self.folder.resolve(), home=Path.home())
        code = await SetupInterruption(
            roots, engine_version=engine_version, config_given=self.config_path is not None
        ).resume()
        if code is not None:
            self.logger.debug("Interrupted setup in %s: resumed.", self.folder)
            return code
        if self.config_path is None:
            self.logger.debug("No configuration file: starting the setup flow in %s.", self.folder)
            return await InitFlow(self.folder, self.version).init()
        self.logger.debug("Configuration file %s: starting the replay in %s.", self.config_path, self.folder)
        return await SetupReplay(self.folder, self.config_path, engine_version=engine_version).replay()
