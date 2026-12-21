from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.exception import SEQaRunnerRuntimeMissing


class ContainerRuntime:
    """Find the container runtime installed on the machine, Docker or Podman.

    Attributes:
        settings (RunnerSettings): The settings of the runner, which list the runtimes to look for.
        search_path (Optional[str]): A ``PATH``-like string to search, or ``None`` for the process's ``PATH``.
        logger (Logger): The logger of the lookup.
    """

    def __init__(
        self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the lookup.

        Args:
            settings (RunnerSettings): The settings of the runner.
            search_path (Optional[str]): A ``PATH``-like string, or ``None`` for the process's ``PATH``.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.settings = settings
        self.search_path = search_path
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self) -> List[str]:
        """Find the first runtime of the settings that is installed.

        Returns:
            List[str]: The absolute path of the runtime, as the head of a command line.

        Raises:
            SEQaRunnerRuntimeMissing: If none of the runtimes is found.
        """
        for name in self.settings.runtimes:
            self.logger.debug("Looking for the runtime %s.", name)
            found = shutil.which(name, path=self.search_path)
            if found:
                self.logger.info("Found the runtime %s at %s.", name, found)
                return [found]
        names = ", ".join(self.settings.runtimes)
        self.logger.error("None of the runtimes %s is installed.", names)
        raise SEQaRunnerRuntimeMissing(
            f"No container runtime was found among {names}.",
            f"Install {self.settings.runtimes[0]} and run the fleet again.",
        )
