from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from hscaffold.model.setup.step.step import SetupStep
from hscaffold.module.setup.generation.state.atomic.exception import SEAtomicWriteUnwritable
from hscaffold.module.setup.generation.state.atomic.write import AtomicWrite
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from tests.setup.scripted.run import ScriptedStepRun


class ScriptedStepRunner(StepRunFactory):
    """A step run factory whose runs follow a script: kill, fail or skip a step, else write its files.

    ``for_step`` binds this same factory to the step, so that every run shares ``performed``.
    """

    def __init__(
        self,
        kill_at: Optional[str] = None,
        kill_after_files: bool = False,
        fail_at: Optional[str] = None,
        skip: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__()
        self.kill_at = kill_at
        self.kill_after_files = kill_after_files
        self.fail_at = fail_at
        self.skip = skip if skip else {}
        self.performed: List[str] = []
        self.runs: List[ScriptedStepRun] = []
        self.bound_step: Optional[SetupStep] = None
        self.bound_root: Optional[Path] = None

    def content(self, step: SetupStep, path: str) -> bytes:
        return f"{step.id} {path}\n".encode()

    def for_step(self, step: SetupStep, project_root: Path) -> ScriptedStepRunner:
        self.bound_step = step
        self.bound_root = project_root
        return self

    def create(self) -> ScriptedStepRun:
        assert self.bound_step is not None
        assert self.bound_root is not None
        run = ScriptedStepRun(self.perform, self.bound_step, self.bound_root)
        self.runs.append(run)
        return run

    def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        self.performed.append(step.id)
        if step.id in self.skip:
            return self.skip[step.id]
        if step.id == self.fail_at:
            raise SEAtomicWriteUnwritable(
                f"Cannot write {step.files[0]}.", "Fix the permission, then run hscaffold init again."
            )
        if step.id == self.kill_at and not self.kill_after_files:
            if step.files:
                whole = self.content(step, step.files[0])
                temporary = AtomicWrite().temporary_path(project_root / step.files[0])
                temporary.parent.mkdir(parents=True, exist_ok=True)
                temporary.write_bytes(whole[: len(whole) // 2])
            raise KeyboardInterrupt
        for path in step.files:
            AtomicWrite().write(project_root / path, self.content(step, path))
        if step.id == self.kill_at:
            raise KeyboardInterrupt
        return None
