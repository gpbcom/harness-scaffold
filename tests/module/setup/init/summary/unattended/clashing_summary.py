from __future__ import annotations

from typing import List

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.module.setup.init.summary.unattended.summary import UnattendedSummary


class ClashingSummary(UnattendedSummary):
    """An unattended summary whose two packs both claim ``README.md``."""

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        return [
            SummaryFileGroup(
                kind=SummaryGroupKind.SKELETON, source=source, step=SummaryStep.LANGUAGES, paths=["README.md"]
            )
            for source in ("python", "typescript")
        ]
