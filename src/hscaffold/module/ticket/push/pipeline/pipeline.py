from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.protection.protection import BitbucketProtectionReader
from hscaffold.extension.adapter.git.github.protection.protection import GitHubProtectionReader
from hscaffold.extension.adapter.git.gitlab.protection.protection import GitLabProtectionReader
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob
from hscaffold.model.module.ticket.done.pack.pack import DonePack


class MergePipeline:
    """Tells whether the project's CI runs the whole suite on the merge before it merges.

    Attributes:
        TEST (ClassVar[str]): The name of the pack step that runs the suite.
        readers (List[ProtectionReader]): The readers of the CI files, one per Git host.
        host (Optional[GitHostAdapter]): The adapter of the project's host, when known.
        logger (Logger): Logger of the check.

    Notes:
        - **Every case that cannot be told is not covered**, so the checks run again.
        - A CI file is read as text and never run, and no command is logged, since it may hold a secret.
    """

    TEST: ClassVar[str] = "test"

    def __init__(
        self,
        readers: Optional[Sequence[ProtectionReader]] = None,
        host: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            readers (Optional[Sequence[ProtectionReader]]): The readers of the CI files, those of GitHub, GitLab
                and Bitbucket when ``None``.
            host (Optional[GitHostAdapter]): The adapter of the project's host, not asked when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        if readers is None:
            readers = [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()]
        self.readers = list(readers)
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reader(self, config: HarnessConfig) -> Optional[ProtectionReader]:
        """Find the reader of the project's host.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Optional[ProtectionReader]: The reader, ``None`` when the host is plain Git, cannot give its
                pipeline files or has no reader.
        """
        match config.git.host:
            case GitHost.PLAIN:
                self.logger.debug("Plain Git runs no pipeline on a merge.")
                return None
        if self.host is not None and isinstance(self.host.pipeline_files(config), Degradation):
            self.logger.debug("The host %s cannot give its pipeline files.", config.git.host.value)
            return None
        reader = next((item for item in self.readers if config.git.host.value == item.HOST_ID), None)
        self.logger.debug("A reader of the host %s is found: %s.", config.git.host.value, reader is not None)
        return reader

    def _jobs(self, reader: ProtectionReader, tree: Path) -> Optional[List[PipelineJob]]:
        """Read every CI file of a tree.

        Args:
            reader (ProtectionReader): The reader of the project's host.
            tree (Path): The project tree.

        Returns:
            Optional[List[PipelineJob]]: The jobs of the files, ``None`` when there is no CI file or when one of
                them cannot be read or parsed.
        """
        paths = sorted(
            path.relative_to(tree).as_posix()
            for pattern in reader.CI_PATHS
            for path in tree.glob(pattern)
            if path.is_file()
        )
        if not paths:
            self.logger.debug("The tree holds no CI file of the host %s.", reader.HOST_ID)
            return None
        jobs: List[PipelineJob] = []
        for path in paths:
            try:
                jobs.extend(reader.read_jobs(tree, path))
            except (SEPipelineReadUnreadableError, SEPipelineReadUnparsableError) as error:
                self.logger.warning("Cannot use the CI file %s: %s.", path, type(error).__name__)
                return None
        self.logger.debug("Read %d jobs from %d CI files.", len(jobs), len(paths))
        return jobs

    def _runs_tests(self, jobs: List[PipelineJob], selected: Sequence[DonePack]) -> bool:
        """Tell whether the jobs run the test command of every selected pack that has one.

        Args:
            jobs (List[PipelineJob]): The jobs of the CI files.
            selected (Sequence[DonePack]): The selected packs.

        Returns:
            bool: True when each test step's arguments appear in the command of a job.
        """
        for pack in selected:
            for step in pack.steps:
                if step.command.name != self.TEST:
                    continue
                wanted = " ".join(step.command.arguments)
                if not any(wanted in job.command for job in jobs):
                    self.logger.debug("No CI job runs the test step of the pack %s.", pack.pack)
                    return False
        self.logger.debug("Every test step of the %d selected packs runs in the CI.", len(selected))
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool:
        """Tell whether the project's CI runs the whole suite on the merge before it merges.

        Args:
            config (HarnessConfig): The harness configuration.
            tree (Path): The project tree holding the CI files.
            selected (Sequence[DonePack]): The packs whose checks are selected.

        Returns:
            bool: True only when the host runs a CI file that holds the test command of every selected pack.
        """
        reader = self._reader(config)
        jobs = None if reader is None else self._jobs(reader, tree)
        covered = jobs is not None and self._runs_tests(jobs, selected)
        self.logger.info("The CI runs the whole suite on the merge: %s.", covered)
        return covered
