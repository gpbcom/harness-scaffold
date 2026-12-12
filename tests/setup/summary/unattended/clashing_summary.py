from __future__ import annotations

from typing import List

from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.model.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.module.setup.summary.unattended.summary import UnattendedSummary


class ClashingSummary(UnattendedSummary):
    """An unattended summary whose two packs both claim ``README.md``."""

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        return [
            SummaryFileGroup(
                kind=SummaryGroupKind.SKELETON, source=source, step=SummaryStep.LANGUAGES, paths=["README.md"]
            )
            for source in ("python", "typescript")
        ]
