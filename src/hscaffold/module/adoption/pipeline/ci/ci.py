from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.exception import SEPipelineReadError
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.module.adoption.pipeline.check.check import CheckCommand
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering


class CiRuleReader:
    """The reader that turns the jobs of the CI files into extracted rules.

    Attributes:
        UNCLAIMED_FILES (ClassVar[Tuple[str, ...]]): The CI files of systems no Git host adapter reads.
        UNCLAIMED_REASON (ClassVar[str]): Why a CI file nobody claims is not read.
        EXCERPT_LENGTH_MAX (ClassVar[int]): The most characters of a command kept as an excerpt.
        root (Path): The project root.
        readers (Sequence[ProtectionReader]): The readers of the Git host adapters, asked in turn.
        numbering (RuleNumbering): The counter of rule ids.
        check (CheckCommand): The reader that names the check of a command.
        logger (Logger): The logger of the reader.

    Notes:
        - A CI file is read as text by its host's reader and never run.
        - **A command reaches a rule masked by the reader, and no secret is logged.**
    """

    UNCLAIMED_FILES: ClassVar[Tuple[str, ...]] = (
        "Jenkinsfile",
        ".buildkite/pipeline.yml",
        ".buildkite/pipeline.yaml",
        ".circleci/config.yml",
        ".travis.yml",
        "azure-pipelines.yml",
    )
    UNCLAIMED_REASON: ClassVar[str] = "Found, and not read: no Git host adapter reads this CI system."
    EXCERPT_LENGTH_MAX: ClassVar[int] = RuleSource.EXCERPT_LENGTH_MAX

    def __init__(
        self,
        root: Path,
        readers: Sequence[ProtectionReader],
        numbering: RuleNumbering,
        check: Optional[CheckCommand] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            readers (Sequence[ProtectionReader]): The readers of the Git host adapters.
            numbering (RuleNumbering): The counter of rule ids.
            check (Optional[CheckCommand]): The reader that names the check of a command, a default one when ``None``.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.root = root
        self.readers = readers
        self.numbering = numbering
        self.check = check if check else CheckCommand()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap(self, path: str, reason: str) -> ScanGap:
        """Build the gap of one CI file.

        Args:
            path (str): The relative path of the file.
            reason (str): Why it is not read.

        Returns:
            ScanGap: The gap.
        """
        return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.CI, subject=path, reason=reason)

    def _claimer(self, path: str) -> Optional[ProtectionReader]:
        """Find the first reader that claims a path.

        Args:
            path (str): The relative path of a CI file.

        Returns:
            Optional[ProtectionReader]: The reader, or ``None`` when none claims the path.
        """
        for reader in self.readers:
            if reader.claims(path):
                self.logger.debug("The reader %s claims %s.", reader.HOST_ID, path)
                return reader
        return None

    def _rule(self, reader: ProtectionReader, job: PipelineJob) -> Optional[ExtractedRule]:
        """Build the rule of one job.

        Args:
            reader (ProtectionReader): The reader that read the job.
            job (PipelineJob): The job.

        Returns:
            Optional[ExtractedRule]: The rule, or ``None`` when the job runs no check and calls nothing.
        """
        tool = self.check.tool(job.command)
        if tool:
            what, shown = tool, job.command
        elif job.calls:
            what, shown = job.calls, job.calls
        else:
            self.logger.debug("The job %s of %s runs no check.", job.job, job.path)
            return None
        source = RuleSource(
            kind=RuleSourceKind.CI,
            path=job.path,
            line_start=job.line_start,
            line_end=job.line_end,
            excerpt=job.command[: self.EXCERPT_LENGTH_MAX],
            read_by=reader.HOST_ID,
            tool=tool,
        )
        return ExtractedRule(
            id=self.numbering.take(),
            statement=f"The `{job.job}` job runs `{what}` and passes before a merge.",
            origin=ExtractedRuleOrigin.CI,
            sources=[source],
            enforcers=[f"CI job {job.job}: {shown}"],
            enforced=True,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def found_ci(self, files: Sequence[FileFinding]) -> bool:
        """Tell whether the project has any CI.

        Args:
            files (Sequence[FileFinding]): The CI files found.

        Returns:
            bool: True when there is a file, or when one of ``UNCLAIMED_FILES`` exists.
        """
        return bool(files) or any((self.root / name).exists() for name in self.UNCLAIMED_FILES)

    def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read the CI files found.

        Args:
            files (Sequence[FileFinding]): The CI files found.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: One rule per job that runs a check or calls another file, and
                one gap per file that is not claimed or cannot be read.
        """
        rules: List[ExtractedRule] = []
        gaps: List[ScanGap] = []
        paths = [found.path for found in files]
        for path in paths:
            reader = self._claimer(path)
            if reader is None:
                self.logger.warning("No Git host adapter reads the CI file %s.", path)
                gaps.append(self._gap(path, self.UNCLAIMED_REASON))
                continue
            try:
                jobs = reader.read_jobs(self.root, path)
            except SEPipelineReadError as error:
                self.logger.warning("The CI file %s is not read: %s", path, error.cause)
                gaps.append(self._gap(path, error.cause))
                continue
            for job in jobs:
                rule = self._rule(reader, job)
                if rule:
                    rules.append(rule)
        for name in self.UNCLAIMED_FILES:
            if name not in paths and (self.root / name).exists():
                self.logger.warning("The CI file %s is found and not read.", name)
                gaps.append(self._gap(name, self.UNCLAIMED_REASON))
        self.logger.info("Read %d CI rules and %d gaps.", len(rules), len(gaps))
        return rules, gaps
