from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.exception import SEPipelineReadError
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob


class StandInReader(ProtectionReader):
    HOST_ID: ClassVar[str] = "stand-in"
    CI_PATHS: ClassVar[Tuple[str, ...]] = (".github/workflows/*.yml",)
    TOKEN_HINT: ClassVar[str] = "a read-only token"

    def __init__(
        self,
        jobs: Optional[Dict[str, List[PipelineJob]]] = None,
        errors: Optional[Dict[str, SEPipelineReadError]] = None,
    ) -> None:
        super().__init__()
        self.jobs = jobs if jobs else {}
        self.errors = errors if errors else {}
        self.read_paths: List[str] = []

    def read_jobs(self, root: Path, path: str) -> List[PipelineJob]:
        self.read_paths.append(path)
        if path in self.errors:
            raise self.errors[path]
        return self.jobs.get(path, [])
