from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.release.build.build import ArtefactBuild
from hscaffold.module.setup.generation.pack.set import PackSet


class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):
    """Factory that builds the build of a release's artefacts.

    Attributes:
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        version (str): The version of the release.
        out_dir (Path): The folder the artefacts' files are gathered in.
        names (Optional[List[str]]): The names of the artefacts to build, ``None`` for every one.
        run_steps (bool): Whether the version and build steps run.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        version: str,
        out_dir: Path,
        names: Optional[Sequence[str]] = None,
        run_steps: bool = True,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version of the release.
            out_dir (Path): The folder the artefacts' files are gathered in.
            names (Optional[Sequence[str]]): The artefacts to build, every one when ``None``, none when empty.
            run_steps (bool): Whether to run the version and build steps.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.version = version
        self.out_dir = out_dir
        self.names = None if names is None else list(names)
        self.run_steps = run_steps
        self.packs = packs
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ArtefactBuild:
        """Build a new build of the artefacts.

        Returns:
            ArtefactBuild: A new runnable, not yet initialised.
        """
        self.logger.debug("Creating the build of the artefacts of %s.", self.version)
        return ArtefactBuild(
            self.root,
            self.config,
            self.version,
            self.out_dir,
            names=self.names,
            run_steps=self.run_steps,
            packs=self.packs,
        )
