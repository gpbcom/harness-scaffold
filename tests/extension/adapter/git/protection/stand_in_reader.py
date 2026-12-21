from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob


class FixedJobsReader(ProtectionReader):
    HOST_ID: ClassVar[str] = "stand-in"
    CI_PATHS: ClassVar[Tuple[str, ...]] = ("ci/*.yml",)
    TOKEN_HINT: ClassVar[str] = "a token with the read-only protection scope"

    def read_jobs(self, root: Path, path: str) -> List[PipelineJob]:
        return [PipelineJob(path=path, job="build", command="make build", line_start=1)]
