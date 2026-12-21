from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.release.suite.suite import ReleaseSuites
from hscaffold.module.setup.generation.pack.set import PackSet


class ReleaseSuitesFactory(RunnableFactory[ReleaseSuites]):
    """Factory that builds the run of the suites of a release.

    Attributes:
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        folder (Path): The folder the reports are written to.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        folder: Path,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (Path): The folder the reports are written to.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.folder = folder
        self.packs = packs
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ReleaseSuites:
        """Build a new run of the suites.

        Returns:
            ReleaseSuites: A new runnable, not yet initialised.
        """
        self.logger.debug("Creating the run of the suites in %s.", self.root)
        return ReleaseSuites(self.root, self.config, self.folder, self.packs)
