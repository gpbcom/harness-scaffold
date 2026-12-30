from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.publish.index.index import ArtefactIndex
from hscaffold.module.board.release.publish.run.run import ArtefactPublishRun
from hscaffold.module.setup.generation.pack.set import PackSet


class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):
    """Factory that builds the publication run of one artefact.

    Attributes:
        root (Path): The root of the project.
        config (HarnessConfig): The validated ``harness.yaml``.
        version (str): The version of the release.
        out_dir (Path): The folder the artefacts' files are gathered in.
        records (List[ReleaseArtefactRecord]): The records of the built files of the release.
        name (str): The name of the artefact to publish.
        index (Optional[ArtefactIndex]): Where the published files are looked up, ``None`` for the default.
        environment (Optional[Mapping[str, str]]): The variables the secret is read from, ``None`` for the default.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        version: str,
        out_dir: Path,
        records: Sequence[ReleaseArtefactRecord],
        name: str,
        index: Optional[ArtefactIndex] = None,
        environment: Optional[Mapping[str, str]] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version of the release.
            out_dir (Path): The folder the artefacts' files are gathered in.
            records (Sequence[ReleaseArtefactRecord]): The records of the built files of the release.
            name (str): The name of the artefact to publish.
            index (Optional[ArtefactIndex]): The index, the run's default when ``None``.
            environment (Optional[Mapping[str, str]]): The variables, the run's default when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.version = version
        self.out_dir = out_dir
        self.records = list(records)
        self.name = name
        self.index = index
        self.environment = environment
        self.packs = packs
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ArtefactPublishRun:
        """Build a new publication run.

        Returns:
            ArtefactPublishRun: A new runnable, not yet initialised.
        """
        self.logger.debug("Creating the publication of %s of %s.", self.name, self.version)
        return ArtefactPublishRun(
            self.root,
            self.config,
            self.version,
            self.out_dir,
            self.records,
            self.name,
            index=self.index,
            environment=self.environment,
            packs=self.packs,
        )
