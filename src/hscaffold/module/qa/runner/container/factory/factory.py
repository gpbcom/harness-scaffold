from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.module.qa.runner.container.container import RunnerContainer


class RunnerContainerFactory(RunnableFactory[RunnerContainer]):
    """Build the container that runs the fleet.

    Attributes:
        runtime (Sequence[str]): The head of the command line, the container runtime.
        settings (RunnerSettings): The settings of the runner.
        spec (Path): The specification export.
        rules (Path): The folder of the deny rules.
        output (Path): The output folder.
        proxy (str): The URL of the egress proxy, an address of the network.
        network (str): The name of the internal network the container runs on.
        command (Sequence[str]): The command run in the container.
        image (Optional[str]): The image, or ``None`` for the one of the settings.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        runtime: Sequence[str],
        settings: RunnerSettings,
        spec: Path,
        rules: Path,
        output: Path,
        proxy: str,
        network: str,
        command: Sequence[str] = (),
        image: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            runtime (Sequence[str]): The head of the command line, the container runtime.
            settings (RunnerSettings): The settings of the runner.
            spec (Path): The specification export.
            rules (Path): The deny rules.
            output (Path): The output folder.
            proxy (str): The URL of the egress proxy, an address of the network.
            network (str): The name of the internal network the container runs on.
            command (Sequence[str]): The command run in the container.
            image (Optional[str]): The image, or ``None`` for the one of the settings.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.runtime = runtime
        self.settings = settings
        self.spec = spec
        self.rules = rules
        self.output = output
        self.proxy = proxy
        self.network = network
        self.command = command
        self.image = image
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> RunnerContainer:
        """Build a new container.

        Returns:
            RunnerContainer: A new container, not yet initialised.
        """
        self.logger.debug("Creating a runner container for the image %s.", self.image or self.settings.image)
        return RunnerContainer(
            self.runtime,
            self.settings,
            self.spec,
            self.rules,
            self.output,
            self.proxy,
            self.network,
            self.command,
            self.image,
        )
