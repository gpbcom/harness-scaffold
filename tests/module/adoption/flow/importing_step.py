from __future__ import annotations

from typing import ClassVar, List, Optional

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.step.step import AdoptStep


class ImportingStep(AdoptStep):
    """A stand-in importer step that notes the source it is given and sets a chosen exit code."""

    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER
    RUNS: ClassVar[List[Optional[ImportSource]]] = []
    EXIT: ClassVar[ExitCode] = ExitCode.SUCCESS

    async def perform(self) -> None:
        """Note the ``import_from`` of the state and set the chosen exit code."""
        ImportingStep.RUNS.append(self.state.import_from)
        self.exit_code = ImportingStep.EXIT
